import React, { useState, useEffect, useCallback, useRef } from "react";
import { Card, Tag, Progress, Alert, Empty, App, Badge } from "antd";
import { WarningOutlined, MobileOutlined, CheckCircleOutlined } from "@ant-design/icons";
import { motion } from "framer-motion";
import { getClassName, isPhone, type CurrentDetection } from "../../types/detection";
import { getCurrentDetection } from "../../api/detection";
import { useChildrenStore } from "../../store/childrenStore";

interface ObjectDetectionPanelProps {
  childId: number;
}

const ObjectDetectionPanel: React.FC<ObjectDetectionPanelProps> = ({ childId }) => {
  const { message } = App.useApp();
  const [current, setCurrent] = useState<CurrentDetection | null>(null);
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const [_phoneAlertShown, setPhoneAlertShown] = useState(false);
  const lastPhoneDetectedRef = useRef<boolean>(false);

  const ws = useChildrenStore((state) => state.ws);
  const children = useChildrenStore((state) => state.children);

  useEffect(() => {
    const child = children.find(c => c.id === childId);
    if (child && child.detected_objects) {
      setCurrent({
        child_id: childId,
        objects: child.detected_objects || [],
        phone_detected: child.phone_detected || false,
        phone_duration: child.phone_duration || 0,
        focus_score: child.average_focus || 0,
        last_update: child.last_update || "",
      });
    }
  }, [childId, children]);

  useEffect(() => {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;

    const handleMessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "detection_update" && data.child_id === childId) {
          setCurrent({
            child_id: data.child_id,
            objects: data.objects || [],
            phone_detected: data.phone_detected || false,
            phone_duration: data.phone_duration || 0,
            focus_score: data.focus_score || 0,
            last_update: data.timestamp || new Date().toISOString(),
          });
          if (data.phone_detected && !lastPhoneDetectedRef.current) {
            message.warning({
              content: `检测到孩子正在使用手机，已持续 ${data.phone_duration || 0} 秒`,
              duration: 5,
            });
            setPhoneAlertShown(true);
          } else if (!data.phone_detected) {
            setPhoneAlertShown(false);
          }
          lastPhoneDetectedRef.current = data.phone_detected || false;
        }
      } catch (error) {
        console.error("[ObjectDetection] WebSocket message parse failed:", error);
      }
    };

    ws.addEventListener("message", handleMessage);
    return () => ws.removeEventListener("message", handleMessage);
  }, [ws, childId, message]);

  const loadCurrentDetection = useCallback(async () => {
    if (!childId) return;
    try {
      const data = await getCurrentDetection(childId);
      if (data) {
        setCurrent(data);
        lastPhoneDetectedRef.current = data.phone_detected || false;
      }
    } catch (error) {
      console.error("[ObjectDetection] Load failed:", error);
    }
  }, [childId]);

  useEffect(() => { loadCurrentDetection(); }, [loadCurrentDetection]);

  const getFocusStatus = () => {
    if (!current) return { color: "default", text: "未知" };
    if (current.focus_score >= 80) return { color: "success", text: "优秀" };
    if (current.focus_score >= 60) return { color: "normal", text: "良好" };
    if (current.focus_score >= 40) return { color: "warning", text: "一般" };
    return { color: "exception", text: "较差" };
  };

  const focusStatus = getFocusStatus();
  const phoneObjects = current?.objects.filter(isPhone) || [];
  const otherObjects = current?.objects.filter(obj => !isPhone(obj)) || [];

  if (!current || current.objects.length === 0) {
    return (
      <Card title="物品监控" className="shadow-sm dark:bg-surface dark:border-border"
        extra={<Tag icon={<CheckCircleOutlined />} color="success">空闲中</Tag>}>
        <Empty description="暂无物品检测数据" image={Empty.PRESENTED_IMAGE_SIMPLE} />
      </Card>
    );
  }

  return (
    <Card title="物品监控" className="shadow-sm dark:bg-surface dark:border-border"
      extra={current?.phone_detected ?
        <Badge status="error" text={<span className="text-red-500 font-medium">检测到手机</span>} /> :
        <Badge status="success" text={<span className="text-green-500">正常</span>} />}>
      <div className="space-y-4">
        {current?.phone_detected && (
          <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.2 }}>
            <Alert type="warning" icon={<WarningOutlined />} message="检测到手机使用"
              description={<div className="mt-1">已使用手机 <span className="font-bold text-orange-600">{current.phone_duration}</span> 秒</div>}
              showIcon banner className="mb-4" />
          </motion.div>
        )}
        {phoneObjects.length > 0 && (
          <motion.div className="p-3 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800"
            initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.2 }}>
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <MobileOutlined className="text-red-500 text-lg" />
                <span className="font-medium text-red-700 dark:text-red-400">手机</span>
              </div>
              <Tag color="error" icon={<WarningOutlined />}>需要关注</Tag>
            </div>
            <div className="flex flex-wrap gap-2 ml-6">
              {phoneObjects.map((obj, idx) => (
                <Tag key={idx} color="error" className="text-base px-2 py-1">{getClassName(obj)}</Tag>
              ))}
            </div>
          </motion.div>
        )}
        {otherObjects.length > 0 && (
          <motion.div className="p-3 rounded-lg bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800"
            initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.2, delay: 0.1 }}>
            <div className="flex items-center gap-2 mb-2">
              <CheckCircleOutlined className="text-blue-500 text-lg" />
              <span className="font-medium text-blue-700 dark:text-blue-400">其他物品</span>
            </div>
            <div className="flex flex-wrap gap-2 ml-6">
              {otherObjects.map((obj, idx) => (
                <Tag key={idx} color="blue" className="text-base px-2 py-1">{getClassName(obj)}</Tag>
              ))}
            </div>
          </motion.div>
        )}
        <div className="mt-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-gray-600 dark:text-textSecondary">专注度评分</span>
            <Tag color={focusStatus.color}>{focusStatus.text}</Tag>
          </div>
          <Progress percent={current?.focus_score || 0}
            status={focusStatus.color as "success" | "normal" | "exception" | "active" | undefined}
            strokeColor={{ "0%": "#ff4d4f", "50%": "#faad14", "100%": "#52c41a" }}
            format={(p) => `${p}%`} trailColor="rgba(0,0,0,0.05)" />
        </div>
        {current?.last_update && (
          <div className="text-xs text-gray-400 dark:text-textSecondary text-right">
            最后更新: {new Date(current.last_update).toLocaleTimeString("zh-CN")}
          </div>
        )}
      </div>
    </Card>
  );
};

export default ObjectDetectionPanel;
