"""
姿态检测模块
使用MediaPipe进行人体姿态估计和检测
"""

import cv2
import mediapipe as mp
import numpy as np
import time
from typing import List, Optional, Tuple

from utils.config import Config
from utils.sliding_window import SlidingWindowCalculator


class PoseDetector:
    """姿态检测器类"""
    
    def __init__(self):
        """初始化姿态检测器"""
        # MediaPipe姿态估计
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(
            model_complexity=Config.POSE_MODEL_COMPLEXITY,
            enable_segmentation=False,
            min_detection_confidence=Config.POSE_MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=Config.POSE_MIN_TRACKING_CONFIDENCE,
        )
        
        # MediaPipe面部网格
        self.mp_face = mp.solutions.face_mesh
        self.face_mesh = self.mp_face.FaceMesh(
            max_num_faces=Config.FACE_MAX_NUM_FACES,
            refine_landmarks=Config.FACE_REFINE_LANDMARKS,
            min_detection_confidence=Config.FACE_MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=Config.FACE_MIN_TRACKING_CONFIDENCE,
        )
        
        # MediaPipe手部检测
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=Config.HANDS_MAX_NUM_HANDS,
            min_detection_confidence=Config.HANDS_MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=Config.HANDS_MIN_TRACKING_CONFIDENCE,
        )
        
        # 面部3D模板用于头部姿态估计
        self.face_3d_template = np.array(
            [
                (0.0, 0.0, 0.0),        # 鼻尖
                (0.0, -63.6, -12.5),    # 下巴
                (-43.3, 32.7, -26.0),   # 左眼角
                (43.3, 32.7, -26.0),    # 右眼角
                (-28.9, -28.9, -24.1),  # 左嘴角
                (28.9, -28.9, -24.1),   # 右嘴角
            ],
            dtype=np.float64,
        )
        self.face_landmark_ids = [1, 152, 33, 263, 61, 291]
        
        # 离座检测计数器
        self.pose_missing_frames = 0
        # 站立/离座连续帧计数器（用于确认，减少误报）
        self.stand_confirm_frames = 0
        self.stand_confirm_threshold = 10  # 需要连续10帧确认才触发离座事件
        
        # 滑动窗口计算器 - 用于姿态稳定性分析
        # 30秒窗口,用于计算姿态稳定性
        self.posture_stability_window = SlidingWindowCalculator(window_size=30.0)
        # 10秒窗口,用于头部姿态分析
        self.head_pose_window = SlidingWindowCalculator(window_size=10.0)
    
    def detect(self, frame: np.ndarray) -> dict:
        """
        检测一帧图像中的姿态和行为

        Args:
            frame: BGR格式的图像

        Returns:
            包含检测结果的字典
        """
        height, width = frame.shape[:2]

        # 降采样到320x240用于推理（提速2-3倍，不影响显示质量）
        small_frame = cv2.resize(frame, (320, 240), interpolation=cv2.INTER_LINEAR)
        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # 处理帧
        results = self.process_frame(rgb_frame)
        pose_results = results['pose']
        face_results = results['face']
        hands_results = results['hands']
        
        # 初始化状态
        statuses = []
        is_alert = False
        events = []
        
        # 检测姿态
        if pose_results and pose_results.pose_landmarks:
            landmarks = pose_results.pose_landmarks.landmark
            
            # 检测坐姿
            head_down, laying = self.detect_posture(landmarks)
            if head_down:
                statuses.append("低头")
                is_alert = True
                events.append({
                    'type': 'head_down',
                    'severity': 'medium',
                    'duration': 1
                })
            if laying:
                statuses.append("趴桌")
                is_alert = True
                events.append({
                    'type': 'laying',
                    'severity': 'high',
                    'duration': 1
                })
            
            # 检测站立/离座
            stand_statuses = self.detect_stand_state(landmarks)
            if stand_statuses:
                statuses.extend(stand_statuses)
                if "离座" in stand_statuses or "站立" in stand_statuses:
                    is_alert = True
                    events.append({
                        'type': 'leave_seat',
                        'severity': 'high',
                        'duration': 1
                    })
            
            # 检测手部行为
            hand_statuses = self.detect_hand_behavior(landmarks, hands_results)
            if hand_statuses:
                statuses.extend(hand_statuses)
                if "疑似玩手机" in hand_statuses:
                    is_alert = True
                    events.append({
                        'type': 'phone_usage',
                        'severity': 'high',
                        'duration': 1
                    })
        else:
            # 姿态丢失
            missing_statuses = self.handle_missing_pose()
            if missing_statuses:
                statuses.extend(missing_statuses)
                is_alert = True
                events.append({
                    'type': 'leave_seat',
                    'severity': 'high',
                    'duration': 1
                })
        
        # 检测头部姿态
        head_pose_statuses = self.detect_head_pose(face_results, width, height)
        if head_pose_statuses:
            statuses.extend(head_pose_statuses)
            if any(s in head_pose_statuses for s in ["向左张望", "向右张望"]):
                # 使用头部稳定性评分辅助判断，减少误报
                head_stability = self.get_head_stability_score()
                if head_stability < 70:  # 头部不稳定（滑动窗口平均偏转>15度）才记录
                    is_alert = True
                    events.append({
                        'type': 'look_around',
                        'severity': 'medium',  # 改为medium，计入异常统计
                        'duration': 1
                    })
        
        # 生成状态文本
        if not statuses:
            status_text = "正常"
        else:
            status_text = ", ".join(statuses)
        
        return {
            'pose_landmarks': pose_results.pose_landmarks if pose_results else None,
            'face_landmarks': face_results.multi_face_landmarks if face_results else None,
            'hands_landmarks': hands_results.multi_hand_landmarks if hands_results else None,
            'status': statuses,
            'status_text': status_text,
            'is_alert': is_alert,
            'events': events,
            'pose_results': pose_results,
            'hands_results': hands_results
        }
    
    def process_frame(self, rgb_image: np.ndarray) -> dict:
        """
        处理一帧图像，进行姿态检测

        Args:
            rgb_image: RGB格式的图像

        Returns:
            包含检测结果的字典
        """
        # 标记为不可写，避免MediaPipe内部拷贝（性能优化）
        rgb_image.flags.writeable = False
        pose_results = self.pose.process(rgb_image)
        face_results = self.face_mesh.process(rgb_image)
        # 仅在检测到人体姿态时才运行手部检测（节省约30%推理时间）
        hands_results = None
        if pose_results and pose_results.pose_landmarks:
            hands_results = self.hands.process(rgb_image)
        rgb_image.flags.writeable = True

        return {
            'pose': pose_results,
            'face': face_results,
            'hands': hands_results,
        }
    
    def detect_posture(self, landmarks) -> Tuple[bool, bool]:
        """
        检测坐姿（低头、趴桌）
        
        Args:
            landmarks: MediaPipe姿态关键点
            
        Returns:
            (是否低头, 是否趴桌)
        """
        nose = landmarks[self.mp_pose.PoseLandmark.NOSE.value]
        left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
        right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
        left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value]
        right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP.value]
        
        shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        hip_y = (left_hip.y + right_hip.y) / 2
        nose_y = nose.y
        
        # 计算姿态指标
        head_shoulder_diff = nose_y - shoulder_y
        torso_length = abs(hip_y - shoulder_y)
        
        # 使用滑动窗口记录姿态稳定性
        current_time = time.time()
        # 记录头肩差值,用于分析姿态稳定性
        self.posture_stability_window.add_value(current_time, head_shoulder_diff)
        
        # 低头检测
        head_down = head_shoulder_diff > Config.HEAD_DOWN_THRESHOLD
        
        # 趴桌检测
        laying = (torso_length < Config.LAYING_TORSO_THRESHOLD and 
                 head_shoulder_diff > Config.LAYING_HEAD_THRESHOLD)
        
        return head_down, laying
    
    def get_posture_stability_score(self) -> float:
        """
        获取姿态稳定性得分(0-100)
        
        基于滑动窗口中姿态的标准差计算稳定性。
        标准差越小,姿态越稳定,得分越高。
        
        Returns:
            稳定性得分(0-100)
        """
        stats = self.posture_stability_window.get_statistics()
        count = stats['count']
        
        if count < 2:
            return 100.0  # 数据不足,默认满分
        
        # 计算标准差
        avg = stats['average']
        max_val = stats['max']
        min_val = stats['min']
        
        if max_val is None or min_val is None:
            return 100.0
        
        # 使用极差作为稳定性指标
        range_val = max_val - min_val
        
        # 极差越小,稳定性越高
        # 极差 < 0.05: 非常稳定 (100分)
        # 极差 0.05-0.15: 较稳定 (80-100分)
        # 极差 0.15-0.30: 一般 (50-80分)
        # 极差 > 0.30: 不稳定 (0-50分)
        if range_val < 0.05:
            score = 100.0
        elif range_val < 0.15:
            score = 100.0 - (range_val - 0.05) * 200  # 线性递减
        elif range_val < 0.30:
            score = 80.0 - (range_val - 0.15) * 200
        else:
            score = max(0.0, 50.0 - (range_val - 0.30) * 100)
        
        return round(score, 2)
    
    def detect_head_pose(self, face_results, width: int, height: int) -> List[str]:
        """
        检测头部姿态（左顾右盼、抬头等）
        
        Args:
            face_results: MediaPipe面部检测结果
            width: 图像宽度
            height: 图像高度
            
        Returns:
            状态列表，如["向左张望", "抬头看远"]
        """
        if not face_results or not face_results.multi_face_landmarks:
            return []
        
        face_landmarks = face_results.multi_face_landmarks[0]
        points_2d = []
        for idx in self.face_landmark_ids:
            lm = face_landmarks.landmark[idx]
            points_2d.append([lm.x * width, lm.y * height])
        points_2d = np.array(points_2d, dtype=np.float64)
        
        # 相机内参矩阵
        focal_length = width
        cam_matrix = np.array(
            [[focal_length, 0, width / 2], [0, focal_length, height / 2], [0, 0, 1]],
            dtype=np.float64,
        )
        dist_coeffs = np.zeros((4, 1))
        
        # 求解头部姿态
        success, rotation_vec, _ = cv2.solvePnP(
            self.face_3d_template,
            points_2d,
            cam_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE,
        )
        if not success:
            return []
        
        rotation_mat, _ = cv2.Rodrigues(rotation_vec)
        yaw = np.degrees(np.arctan2(rotation_mat[1, 0], rotation_mat[0, 0]))
        pitch = np.degrees(np.arctan2(-rotation_mat[2, 0], rotation_mat[2, 2]))
        
        # 使用滑动窗口记录头部姿态
        current_time = time.time()
        # 记录yaw角度的绝对值,用于分析头部稳定性
        self.head_pose_window.add_value(current_time, abs(yaw))
        
        statuses = []
        # 左顾右盼检测
        if yaw > Config.LOOK_AROUND_YAW_THRESHOLD:
            statuses.append("向右张望")
        elif yaw < -Config.LOOK_AROUND_YAW_THRESHOLD:
            statuses.append("向左张望")
        
        # 抬头/低头检测
        if pitch > Config.LOOK_UP_PITCH_THRESHOLD:
            statuses.append("抬头看远")
        elif pitch < Config.LOOK_DOWN_PITCH_THRESHOLD:
            statuses.append("视线离开作业")
        
        return statuses
    
    def get_head_stability_score(self) -> float:
        """
        获取头部稳定性得分(0-100)
        
        基于滑动窗口中头部yaw角度的平均值计算稳定性。
        平均yaw角度越小,头部越稳定,得分越高。
        
        Returns:
            稳定性得分(0-100)
        """
        avg_yaw = self.head_pose_window.get_average()
        
        # yaw角度越小,头部越稳定
        # < 5度: 非常稳定 (100分)
        # 5-15度: 较稳定 (80-100分)
        # 15-30度: 一般 (50-80分)
        # > 30度: 不稳定 (0-50分)
        if avg_yaw < 5:
            score = 100.0
        elif avg_yaw < 15:
            score = 100.0 - (avg_yaw - 5) * 2
        elif avg_yaw < 30:
            score = 80.0 - (avg_yaw - 15) * 2
        else:
            score = max(0.0, 50.0 - (avg_yaw - 30) * 1.67)
        
        return round(score, 2)
    
    def detect_stand_state(self, landmarks) -> List[str]:
        """
        检测站立/离座状态（带连续帧确认，减少误报）

        Args:
            landmarks: MediaPipe姿态关键点

        Returns:
            状态列表，如["站立", "疑似离座"]
        """
        self.pose_missing_frames = 0
        statuses = []

        left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value]
        right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP.value]
        left_knee = landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value]
        right_knee = landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE.value]

        hip_y = (left_hip.y + right_hip.y) / 2
        knee_y = (left_knee.y + right_knee.y) / 2

        # 检测是否有站立/离座迹象
        is_standing = False
        if hip_y < Config.STANDING_HIP_Y_THRESHOLD:
            statuses.append("疑似离座")
            is_standing = True
        elif (knee_y - hip_y) < Config.STANDING_KNEE_HIP_DIFF:
            statuses.append("站立")
            is_standing = True

        # 连续帧确认机制：只有连续多帧检测到才确认
        if is_standing:
            self.stand_confirm_frames += 1
        else:
            self.stand_confirm_frames = max(0, self.stand_confirm_frames - 2)  # 快速衰减

        # 只有超过确认阈值才在状态中标记为确认的离座/站立
        # 否则只是"疑似"，不会触发事件
        if is_standing and self.stand_confirm_frames < self.stand_confirm_threshold:
            # 还未确认，将状态改为疑似（不触发leave_seat事件）
            statuses = ["疑似离座"] if statuses else []

        return statuses
    
    def handle_missing_pose(self) -> List[str]:
        """
        处理姿态丢失情况（可能离座）
        
        Returns:
            状态列表，如果检测到离座则返回["离座"]
        """
        self.pose_missing_frames += 1
        if self.pose_missing_frames > Config.LEAVE_FRAME_THRESHOLD:
            return ["离座"]
        return []
    
    def detect_hand_behavior(self, pose_landmarks: Optional[any], 
                            hands_results) -> List[str]:
        """
        检测手部行为（摸头、玩手机等）
        
        Args:
            pose_landmarks: MediaPipe姿态关键点（可为None）
            hands_results: MediaPipe手部检测结果
            
        Returns:
            状态列表，如["摸头/揉眼", "疑似玩手机"]
        """
        statuses = []
        wrist_points = []
        
        # 获取手腕位置
        if hands_results and hands_results.multi_hand_landmarks:
            for hand_landmarks in hands_results.multi_hand_landmarks:
                wrist = hand_landmarks.landmark[self.mp_hands.HandLandmark.WRIST]
                wrist_points.append((wrist.x, wrist.y))
        elif pose_landmarks:
            left_wrist = pose_landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value]
            right_wrist = pose_landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST.value]
            wrist_points.extend([(left_wrist.x, left_wrist.y), (right_wrist.x, right_wrist.y)])
        
        # 获取鼻子和肩膀位置
        if not pose_landmarks:
            nose_point = None
            shoulder_y = 0.5
        else:
            nose_point = pose_landmarks[self.mp_pose.PoseLandmark.NOSE.value]
            left_shoulder = pose_landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            right_shoulder = pose_landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        
        # 检测摸头/揉眼
        if nose_point:
            nose_xy = np.array([nose_point.x, nose_point.y])
            for wrist in wrist_points:
                wrist_xy = np.array(wrist)
                if (np.linalg.norm(wrist_xy - nose_xy) < Config.HAND_NEAR_FACE_DISTANCE and 
                    wrist[1] < shoulder_y + Config.HAND_NEAR_FACE_Y_OFFSET):
                    statuses.append("摸头/揉眼")
                    break
        
        # 检测疑似玩手机（双手靠近且在肩膀下方）
        if len(wrist_points) >= 2:
            wrist_a = np.array(wrist_points[0])
            wrist_b = np.array(wrist_points[1])
            dist = np.linalg.norm(wrist_a - wrist_b)
            center_y = (wrist_points[0][1] + wrist_points[1][1]) / 2
            if (dist < Config.PHONE_DETECTION_DISTANCE and 
                center_y > shoulder_y + Config.PHONE_DETECTION_Y_OFFSET):
                statuses.append("疑似玩手机")
        
        return statuses
    
    def draw_landmarks(self, frame: np.ndarray, pose_results, hands_results) -> np.ndarray:
        """
        在图像上绘制姿态和手部关键点
        
        Args:
            frame: BGR格式图像
            pose_results: MediaPipe姿态检测结果
            hands_results: MediaPipe手部检测结果
            
        Returns:
            绘制了关键点的图像
        """
        # 绘制姿态关键点
        if pose_results and pose_results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                frame,
                pose_results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing.DrawingSpec(
                    color=(0, 255, 0), thickness=2, circle_radius=2
                ),
            )
        
        # 绘制手部关键点
        if hands_results and hands_results.multi_hand_landmarks:
            for hand_landmarks in hands_results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing.DrawingSpec(color=(0, 255, 255), thickness=2, circle_radius=2),
                    self.mp_drawing.DrawingSpec(color=(0, 128, 255), thickness=2, circle_radius=2),
                )
        
        return frame
    
    def close(self):
        """关闭检测器，释放资源"""
        if hasattr(self, 'pose'):
            self.pose.close()
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
        if hasattr(self, 'hands'):
            self.hands.close()
