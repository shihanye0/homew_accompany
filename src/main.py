"""
作业陪伴系统 - 主程序入口
使用模块化架构重构
"""

import cv2

from .core.pose_detector import PoseDetector
from .core.focus_analyzer import FocusAnalyzer
from .utils.camera import CameraManager
from .utils.drawing import DrawingUtils
from .utils.config import Config


class HomeworkCompanion:
    """作业陪伴系统主类"""
    
    def __init__(self, camera_index: int = None):
        """
        初始化系统
        
        Args:
            camera_index: 摄像头索引，默认使用配置值
        """
        # 确保目录存在
        Config.ensure_directories()
        
        # 初始化组件
        self.camera = CameraManager(
            camera_index=camera_index or Config.DEFAULT_CAMERA_INDEX,
            width=Config.CAMERA_WIDTH,
            height=Config.CAMERA_HEIGHT
        )
        self.pose_detector = PoseDetector()
        self.focus_analyzer = FocusAnalyzer()
        self.drawing_utils = DrawingUtils()
        
        # 打开摄像头
        if not self.camera.open():
            raise RuntimeError("无法打开摄像头，请检查设备连接。")
    
    def run(self):
        """运行主循环"""
        print("作业陪伴系统已启动，按 'q' 键退出")
        
        while True:
            success, frame = self.camera.read()
            if not success:
                print("无法从摄像头读取画面，尝试重新连接...")
                break
            
            # 转换颜色空间（MediaPipe需要RGB）
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            height, width = frame.shape[:2]
            
            # 进行姿态检测
            results = self.pose_detector.process_frame(rgb)
            pose_results = results['pose']
            face_results = results['face']
            hands_results = results['hands']
            
            # 收集所有状态
            status_texts = []
            pose_landmarks = None
            
            if pose_results and pose_results.pose_landmarks:
                pose_landmarks = pose_results.pose_landmarks.landmark
                
                # 检测坐姿
                head_down, laying = self.pose_detector.detect_posture(pose_landmarks)
                if head_down:
                    status_texts.append("低头")
                if laying:
                    status_texts.append("趴桌")
                
                # 检测站立/离座状态
                status_texts.extend(self.pose_detector.detect_stand_state(pose_landmarks))
            else:
                # 处理姿态丢失情况
                status_texts.extend(self.pose_detector.handle_missing_pose())
            
            # 检测头部姿态
            status_texts.extend(
                self.pose_detector.detect_head_pose(face_results, width, height)
            )
            
            # 检测手部行为
            status_texts.extend(
                self.pose_detector.detect_hand_behavior(pose_landmarks, hands_results)
            )
            
            # 去重状态文本
            status_texts = list(dict.fromkeys(status_texts))  # 保持顺序的去重
            
            # 更新专注度
            focus_score = self.focus_analyzer.update(status_texts)
            
            # 绘制姿态关键点
            frame = self.pose_detector.draw_landmarks(frame, pose_results, hands_results)
            
            # 绘制状态文本
            overlay = " | ".join(status_texts) if status_texts else "状态良好"
            frame = self.drawing_utils.draw_status_text(
                frame, overlay, bool(status_texts)
            )
            
            # 绘制专注度仪表
            frame = self.drawing_utils.draw_focus_meter(frame, focus_score)
            
            # 绘制强提醒横幅
            strong_alert = self.focus_analyzer.get_strong_alert()
            if strong_alert:
                frame = self.drawing_utils.draw_alert_banner(frame, strong_alert)
            
            # 显示图像
            cv2.imshow("作业陪伴系统 - Homework Companion Monitor", frame)
            
            # 检查退出
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        
        self.release()
    
    def release(self):
        """释放资源"""
        self.camera.release()
        cv2.destroyAllWindows()
        print("系统已关闭")


if __name__ == "__main__":
    try:
        companion = HomeworkCompanion(camera_index=0)
        companion.run()
    except KeyboardInterrupt:
        print("\n用户中断程序")
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()

