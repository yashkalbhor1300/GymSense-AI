
import cv2
import av
import mediapipe as mp
import streamlit as st

from streamlit_webrtc import (
    webrtc_streamer,
    VideoProcessorBase,
    RTCConfiguration
)

from core.vision.pose_detector import PoseDetector
from core.exercise.rep_counter import (
    create_exercise_counter,
    EXERCISE_CONFIGS
)
from core.exercise.form_analyzer import FormAnalyzer
from core.tracking.workout_tracker import WorkoutTracker
from utils.helpers import calculate_angle


# --------------------------------------------------
# EXERCISE LANDMARK CONFIGURATION
# --------------------------------------------------

POSE = mp.solutions.pose.PoseLandmark

EXERCISE_LANDMARKS = {
    "Squats": (
        POSE.LEFT_HIP.value,
        POSE.LEFT_KNEE.value,
        POSE.LEFT_ANKLE.value
    ),
    "Lunges": (
        POSE.LEFT_HIP.value,
        POSE.LEFT_KNEE.value,
        POSE.LEFT_ANKLE.value
    ),
    "Push-ups": (
        POSE.LEFT_SHOULDER.value,
        POSE.LEFT_ELBOW.value,
        POSE.LEFT_WRIST.value
    ),
    "Bicep Curls": (
        POSE.LEFT_SHOULDER.value,
        POSE.LEFT_ELBOW.value,
        POSE.LEFT_WRIST.value
    ),
    "Shoulder Press": (
        POSE.LEFT_SHOULDER.value,
        POSE.LEFT_ELBOW.value,
        POSE.LEFT_WRIST.value
    )
}


class GymWorkoutProcessor(VideoProcessorBase):

    def __init__(self, exercise_name):
        self.exercise_name = exercise_name

        config = EXERCISE_CONFIGS[exercise_name]

        self.counter = create_exercise_counter(exercise_name)
        self.pose_detector = PoseDetector()
        self.form_analyzer = FormAnalyzer()

        self.last_angle = None
        self.feedback = "Stand in camera view to begin"

        self.form_result = {
            "depth": "Waiting for squat",
            "back": "Waiting for pose",
            "lean_angle": None,
            "feedback": "Position your body in camera view"
        }

        self.deepest_score = None
        self.deepest_form_result = None

    def reset_counter(self):
        self.counter.reset()
        self.deepest_score = None
        self.deepest_form_result = None

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")
        height, width, _ = image.shape

        image, results = self.pose_detector.detect(image)

        if results.pose_landmarks:

            landmarks = results.pose_landmarks.landmark

            left_ids = EXERCISE_LANDMARKS[self.exercise_name]

            if self.exercise_name in ("Squats", "Lunges"):
                right_ids = (
                    POSE.RIGHT_HIP.value,
                    POSE.RIGHT_KNEE.value,
                    POSE.RIGHT_ANKLE.value
                )
                left_shoulder_id = POSE.LEFT_SHOULDER.value
                right_shoulder_id = POSE.RIGHT_SHOULDER.value

            else:
                right_ids = (
                    POSE.RIGHT_SHOULDER.value,
                    POSE.RIGHT_ELBOW.value,
                    POSE.RIGHT_WRIST.value
                )
                left_shoulder_id = POSE.LEFT_SHOULDER.value
                right_shoulder_id = POSE.RIGHT_SHOULDER.value

            left_visibility = min(
                landmarks[i].visibility
                for i in left_ids
            )

            right_visibility = min(
                landmarks[i].visibility
                for i in right_ids
            )

            use_left = left_visibility >= right_visibility

            selected_ids = left_ids if use_left else right_ids

            shoulder_id = (
                left_shoulder_id
                if use_left
                else right_shoulder_id
            )

            visibility = max(
                left_visibility,
                right_visibility
            )

            if visibility >= 0.5:

                first, middle, last = [
                    landmarks[i] for i in selected_ids
                ]

                shoulder = landmarks[shoulder_id]

                angle = calculate_angle(
                    (first.x, first.y),
                    (middle.x, middle.y),
                    (last.x, last.y)
                )

                self.last_angle = angle

                previous_stage = self.counter.stage

                reps, stage = self.counter.update(angle)

                # Squat-specific depth and posture feedback.
                if self.exercise_name == "Squats":

                    current_form = self.form_analyzer.analyze(
                        shoulder,
                        first,
                        middle,
                        last
                    )

                    depth_score = first.y - middle.y

                    if stage == "DOWN":

                        if (
                            self.deepest_score is None
                            or depth_score > self.deepest_score
                        ):
                            self.deepest_score = depth_score
                            self.deepest_form_result = current_form

                        if self.deepest_form_result is not None:
                            self.form_result = self.deepest_form_result

                        self.feedback = (
                            "Squat detected - push back up!"
                        )

                    elif (
                        previous_stage == "DOWN"
                        and stage == "UP"
                    ):

                        if self.deepest_form_result is not None:
                            self.form_result = self.deepest_form_result

                        self.deepest_score = None
                        self.deepest_form_result = None

                        self.feedback = (
                            "Squat completed! Prepare for next rep"
                        )

                    else:
                        self.feedback = (
                            "Stand ready for your next squat"
                        )

                else:
                    # Other exercises currently use angle-based
                    # repetition tracking, not full form assessment.
                    self.form_result = {
                        "depth": "Not assessed",
                        "back": "Not assessed",
                        "lean_angle": None,
                        "feedback": (
                            "Angle-based repetition tracking active"
                        )
                    }

                    if stage == "DOWN":
                        self.feedback = (
                            f"{self.exercise_name}: return to the starting position"
                        )
                    else:
                        self.feedback = (
                            f"Ready for next {self.exercise_name.lower()} rep"
                        )

                # Camera overlay.
                cv2.putText(
                    image,
                    f"Exercise: {self.exercise_name}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    image,
                    f"Angle: {int(angle)} deg",
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    image,
                    f"Reps: {reps}",
                    (20, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 0),
                    3
                )

                cv2.putText(
                    image,
                    f"Stage: {stage}",
                    (20, 160),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                if self.exercise_name == "Squats":

                    cv2.putText(
                        image,
                        f"Depth: {self.form_result['depth']}",
                        (20, 200),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 255),
                        2
                    )

            else:
                self.feedback = (
                    "Move into full camera view"
                )

        else:
            self.feedback = (
                "Body not detected - adjust camera"
            )

        cv2.putText(
            image,
            self.feedback,
            (20, height - 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )


# --------------------------------------------------
# STREAMLIT PAGE
# --------------------------------------------------

st.set_page_config(
    page_title="Live Workout | GymSense AI",
    page_icon="💪",
    layout="wide"
)

st.title("🏋️ GymSense AI - Live Workout")

st.write(
    "Select an exercise and track your repetitions in real time."
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "workout_tracker" not in st.session_state:
    st.session_state.workout_tracker = WorkoutTracker()

if "gym_processor" not in st.session_state:
    st.session_state.gym_processor = None

if "body_weight" not in st.session_state:
    st.session_state.body_weight = 70.0


# --------------------------------------------------
# EXERCISE SELECTOR
# --------------------------------------------------

st.subheader("Select Your Exercise")

exercise_names = list(EXERCISE_CONFIGS.keys())

selected_exercise = st.selectbox(
    "Choose exercise",
    exercise_names,
    index=0,
    disabled=st.session_state.workout_tracker.is_active
)

# Clear the previous processor when changing exercises.
if (
    st.session_state.get("active_exercise")
    != selected_exercise
):
    st.session_state.gym_processor = None
    st.session_state.active_exercise = selected_exercise


st.info(
    f"Selected exercise: {selected_exercise}. "
    "Keep the relevant joints visible and use a side-view camera."
)


# --------------------------------------------------
# LIVE CAMERA
# --------------------------------------------------

st.subheader("Live Exercise Detection")

exercise_key = selected_exercise.lower().replace(" ", "-")

webrtc_ctx = webrtc_streamer(
    key=f"gym-workout-{exercise_key}",
    video_processor_factory=lambda: GymWorkoutProcessor(
        selected_exercise
    ),
    media_stream_constraints={
        "video": True,
        "audio": False
    },
    rtc_configuration=RTCConfiguration(
        {
            "iceServers": [
                {
                    "urls": [
                        "stun:stun.l.google.com:19302"
                    ]
                }
            ]
        }
    ),
    async_processing=True
)

if webrtc_ctx.video_processor is not None:
    st.session_state.gym_processor = webrtc_ctx.video_processor


tracker = st.session_state.workout_tracker
processor = st.session_state.gym_processor


# --------------------------------------------------
# WORKOUT CONTROLS
# --------------------------------------------------

st.divider()
st.subheader("Workout Controls")

col1, col2, col3 = st.columns(3)

with col1:

    if st.button(
        "▶ Start Workout",
        disabled=tracker.is_active,
        use_container_width=True
    ):

        tracker.start_workout()

        if processor is not None:
            processor.reset_counter()

        st.rerun()


with col2:

    if st.button(
        "＋ Finish Set",
        disabled=not tracker.is_active,
        use_container_width=True
    ):

        current_reps = (
            processor.counter.reps
            if processor is not None
            else 0
        )

        tracker.add_set(current_reps)

        if processor is not None:
            processor.reset_counter()

        st.rerun()


with col3:

    if st.button(
        "■ Finish Workout",
        disabled=not tracker.is_active,
        use_container_width=True
    ):

        current_reps = (
            processor.counter.reps
            if processor is not None
            else 0
        )

        tracker.finish_workout(current_reps)

        if processor is not None:
            processor.reset_counter()

        st.rerun()


# --------------------------------------------------
# WORKOUT SUMMARY
# --------------------------------------------------

st.divider()
st.subheader("Workout Summary")

st.number_input(
    "Body weight (kg) — for rough calorie estimation",
    min_value=30.0,
    max_value=200.0,
    step=1.0,
    key="body_weight"
)


@st.fragment(run_every="1s")
def show_workout_metrics():

    tracker = st.session_state.workout_tracker
    processor = st.session_state.gym_processor

    current_reps = (
        processor.counter.reps
        if processor is not None and tracker.is_active
        else 0
    )

    total_reps = tracker.total_reps(current_reps)
    duration = tracker.format_duration()
    completed_sets = len(tracker.sets)

    weight = st.session_state.body_weight
    minutes = tracker.elapsed_seconds() / 60

    calories = round(
        5 * 3.5 * weight / 200 * minutes,
        1
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Reps", total_reps)
    c2.metric("Completed Sets", completed_sets)
    c3.metric("Duration", duration)
    c4.metric("Est. Calories", f"{calories} kcal")

    if tracker.is_active:
        st.success("Workout in progress")
        st.caption(f"Current set: {current_reps} reps")

    elif tracker.end_time is not None:
        st.success("Workout completed!")

    else:
        st.info("Press Start Workout to begin.")

    if tracker.sets:

        st.markdown("**Set Breakdown**")

        for index, reps in enumerate(
            tracker.sets,
            start=1
        ):
            st.write(f"Set {index}: {reps} reps")


show_workout_metrics()


# --------------------------------------------------
# FORM FEEDBACK
# --------------------------------------------------

st.divider()
st.subheader("Exercise Feedback")

if processor is not None:

    result = processor.form_result

    if selected_exercise == "Squats":

        st.write(f"**Squat depth:** {result['depth']}")
        st.write(f"**Back posture:** {result['back']}")

        if result["lean_angle"] is not None:
            st.write(
                f"**Estimated torso lean:** "
                f"{result['lean_angle']}°"
            )

        st.info(result["feedback"])

    else:

        st.write(f"**Exercise:** {selected_exercise}")

        if processor.last_angle is not None:
            st.write(
                f"**Current joint angle:** "
                f"{processor.last_angle:.1f}°"
            )

        st.info(
            "Repetition tracking is active. "
            "Detailed form analysis for this exercise "
            "has not been implemented yet."
        )

else:
    st.info(
        "Start your camera to receive exercise tracking."
    )


st.caption(
    "GymSense AI uses experimental computer-vision estimates. "
    "It is not a certified assessment of exercise safety or technique."
)

st.warning(
    "Rep-counting thresholds are initial prototype values. "
    "Camera angle, visibility, movement speed and body proportions "
    "can affect accuracy. Use controlled movements and stop if "
    "you experience pain."
)
