import React, { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { Card, Button, Input, Tag, Empty, List, App, Timeline, Progress, Alert, Space } from 'antd';
import { ReloadOutlined, SendOutlined, ClockCircleOutlined, WarningOutlined, ExclamationCircleOutlined, InfoCircleOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import { useChildrenStore } from '../../store/childrenStore';
import { getChildCurrentStatus } from '../../api/children';
import { getChildMessages, sendMessage as sendMessageAPI } from '../../api/messages';
import { formatDuration, formatDateTime } from '../../utils/format';
import PostureDistributionChart from '../../components/Charts/PostureDistributionChart';
import FocusTrendLineChart from '../../components/Charts/FocusTrendLineChart';
import { SkeletonStatCard, SkeletonChart, SkeletonList } from '../../components/Common/SkeletonLoader';
import { ResponsiveGrid } from '../../components/Layout/ResponsiveGrid';
import { ThemeToggle } from '../../components/Common/ThemeToggle';
import { fadeInVariants } from '../../config/motion';
import type { Message } from '../../types/models';
import ObjectDetectionPanel from './ObjectDetection';

const { TextArea } = Input;

interface FocusTrendPoint {
  timestamp: number;
  score: number;
}

interface CurrentStatus {
  is_online: boolean;
  realtime_focus: number;
  average_focus: number;
  current_focus_score: number;
  current_posture: string;
  posture_distribution: Record<string, number>;
  focus_trend: FocusTrendPoint[];
  session_duration: number;
  recent_alerts: Array<{
    id: number;
    type: string;
    message: string;
    timestamp: string;
    severity: string;
  }>;
  last_update?: string;
}

const Monitor: React.FC = () => {
  const { message } = App.useApp();
  const selectedChildId = useChildrenStore((state) => state.selectedChildId);
  const selectedChild = useChildrenStore((state) =>
    state.children.find(c => c.id === state.selectedChildId) || null
  );
  const childrenLoading = useChildrenStore((state) => state.isLoading);
  const childrenList = useChildrenStore((state) => state.children);
  const { updateChildStatus } = useChildrenStore();
  const [status, setStatus] = useState<CurrentStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [message_text, setMessageText] = useState('');
  const [sending, setSending] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const lastErrorRef = useRef<number>(0); // 防止重复弹出错误提示
  const lastSuccessTimeRef = useRef<number>(Date.now());
  const [isStale, setIsStale] = useState(false);
  const [wsStatus, setWsStatus] = useState<number>(WebSocket.CLOSED); // WebSocket连接状态
  const prevWsStatusRef = useRef<number>(WebSocket.CLOSED); // 【性能优化】追踪上次的WS状态，避免不必要的重渲染

  // 监听WebSocket状态变化
  useEffect(() => {
    const { ws } = useChildrenStore.getState();
    if (!ws) {
      // 【性能优化】只有状态变化时才更新
      if (prevWsStatusRef.current !== WebSocket.CLOSED) {
        prevWsStatusRef.current = WebSocket.CLOSED;
        setWsStatus(WebSocket.CLOSED);
      }
      return;
    }

    // 初始状态
    if (prevWsStatusRef.current !== ws.readyState) {
      prevWsStatusRef.current = ws.readyState;
      setWsStatus(ws.readyState);
    }

    // 【性能优化】定时检查WebSocket状态，但只在状态变化时更新
    const interval = setInterval(() => {
      const { ws: currentWs } = useChildrenStore.getState();
      if (currentWs && prevWsStatusRef.current !== currentWs.readyState) {
        prevWsStatusRef.current = currentWs.readyState;
        setWsStatus(currentWs.readyState);
      }
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // 加载当前状态（依赖 selectedChildId 而非 selectedChild 对象引用）
  const loadStatus = useCallback(async () => {
    if (!selectedChildId) return;

    // 优先使用WebSocket推送的实时数据
    const wsChild = childrenList.find(c => c.id === selectedChildId);
    if (wsChild) {
      // 【关键修复】只要 WebSocket 显示在线 (is_online === true)，就信任 WS 数据
      // 不再依赖 wsAge 来判断数据是否新鲜，因为:
      // 1. 服务端现在正确发送 is_online 基于 WebSocket 连接状态
      // 2. last_update 可能因为会话结束而变旧，但连接状态是实时的
      // 只有当 WebSocket 显示离线时才切换到 HTTP
      const isOnline = wsChild.is_online === true;

      if (isOnline) {
        // WebSocket 在线，信任 WS 数据
        console.log('[Monitor] 使用WebSocket数据: is_online=', wsChild.is_online, 'posture=', wsChild.current_posture);
        setStatus({
          is_online: true,
          realtime_focus: wsChild.realtime_focus || 0,
          average_focus: wsChild.average_focus || 0,
          current_focus_score: wsChild.average_focus || 0,
          current_posture: wsChild.current_posture || '未检测',
          posture_distribution: wsChild.posture_distribution || {},
          focus_trend: wsChild.focus_trend || [],
          session_duration: wsChild.session_duration || 0,
          recent_alerts: wsChild.recent_alerts || [],
          last_update: wsChild.last_update || new Date().toISOString()
        });
        lastSuccessTimeRef.current = Date.now();
        setIsStale(false);
        return;
      }

      // WebSocket 显示离线，切换到 HTTP 验证
      console.log('[Monitor] WS显示离线，切换HTTP验证: is_online=', wsChild.is_online);
    } else {
      console.log('[Monitor] 无WS数据，使用HTTP轮询');
    }

    // WebSocket数据不可用时，回退到HTTP轮询
    setLoading(true);
    try {
      const response = await getChildCurrentStatus(selectedChildId);
      // axios拦截器已解包response.data，这里response就是API返回的数据
      const statusData = response?.data ?? response;
      console.log('[Monitor] HTTP状态数据: is_online=', statusData?.is_online, 'posture=', statusData?.current_posture);
      setStatus(statusData);
      lastSuccessTimeRef.current = Date.now();
      setIsStale(false);

      // 同步更新 childrenStore，确保 Dashboard 和 Monitor 状态一致
      if (statusData) {
        updateChildStatus(selectedChildId, statusData.is_online);
      }
    } catch (error: any) {
      // 检查数据是否已陈旧（距上次成功超过30秒）
      if (Date.now() - lastSuccessTimeRef.current > 30000) {
        setIsStale(true);
      }
      // 轮询失败时抑制重复toast，每30秒最多显示一次
      const now = Date.now();
      if (now - lastErrorRef.current > 30000) {
        console.error('[Monitor] 状态轮询失败:', error?.message || error);
        message.error('获取监控状态失败，请检查网络连接');
        lastErrorRef.current = now;
      }
    } finally {
      setLoading(false);
    }
  }, [selectedChildId, childrenList]);

  // 加载消息历史
  const loadMessages = useCallback(async () => {
    if (!selectedChildId) return;

    setLoadingMessages(true);
    try {
      const response: any = await getChildMessages(selectedChildId);
      // API返回 {status: "success", data: [...]}
      const data = Array.isArray(response) ? response : (response.data || []);
      // 按时间降序排序(最新的在前),显示最近10条
      const sortedMessages = [...data].sort((a, b) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      );
      setMessages(sortedMessages.slice(0, 10));
    } catch (error) {
      console.error('加载消息历史失败:', error);
      message.error('加载消息历史失败');
    } finally {
      setLoadingMessages(false);
    }
  }, [selectedChildId]);

  // WebSocket 连接由 MainLayout 全局管理，此处无需独立管理
  // 状态轮询（30秒间隔，WS 推送为主通道，HTTP 仅兜底）
  useEffect(() => {
    if (!selectedChildId) return;
    loadStatus();
    const interval = setInterval(loadStatus, 30000); // 30秒兜底轮询
    return () => clearInterval(interval);
  }, [selectedChildId]);

  // 消息加载（独立 effect，不影响轮询）
  useEffect(() => {
    if (!selectedChildId) return;
    loadMessages();
  }, [selectedChildId]);

  // 发送鼓励消息
  const sendMessage = useCallback(async () => {
    if (!selectedChildId || !message_text.trim()) {
      message.warning('请输入消息内容');
      return;
    }

    setSending(true);
    try {
      await sendMessageAPI(selectedChildId, message_text.trim());
      message.success('消息已发送');
      setMessageText('');
      // 刷新消息列表
      await loadMessages();
    } catch (error) {
      console.error('发送消息失败:', error);
      message.error('发送失败');
    } finally {
      setSending(false);
    }
  }, [selectedChildId, message_text, loadMessages]);

  // 快捷消息
  const quickMessages = useMemo(() => ['加油！', '休息一下', '注意坐姿', '保持专注'], []);

  if (childrenLoading || (childrenList.length === 0 && !selectedChild)) {
    return (
      <div className="p-6 space-y-6">
        <Card title="📊 实时状态" className="shadow-sm dark:bg-surface dark:border-border">
          <ResponsiveGrid gap="md">
            <SkeletonStatCard />
            <SkeletonStatCard />
            <SkeletonStatCard />
            <SkeletonStatCard />
          </ResponsiveGrid>
        </Card>
      </div>
    );
  }

  if (!selectedChild) {
    return (
      <motion.div
        className="flex items-center justify-center h-full"
        initial="initial"
        animate="animate"
        variants={fadeInVariants}
      >
        <Empty description="请先选择一个孩子" />
      </motion.div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* 页面标题 */}
      <motion.div 
        className="flex items-center justify-between"
        initial="initial"
        animate="animate"
        variants={fadeInVariants}
      >
        <div>
          <h1 className="text-2xl font-bold text-gray-800 dark:text-text">
            {status?.is_online ? '🟢' : '🔴'} 实时监控 - {selectedChild.nickname || selectedChild.username}
          </h1>
          <p className="text-gray-500 dark:text-textSecondary mt-1">
            最后更新: {status?.last_update ? new Date(status.last_update).toLocaleTimeString() : (status ? '刚刚' : '加载中...')}
            {isStale && ' (连接可能中断)'}
            {' | '}
            <span className={status?.is_online ? 'text-green-500' : 'text-orange-500'}>
              {status?.is_online ? '🟢 学习中' :
               '🔴 离线'}
            </span>
            {wsStatus === WebSocket.OPEN && (
              <span className="text-green-400 ml-2 text-xs">● 实时推送</span>
            )}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <ThemeToggle />
          <Button
            icon={<ReloadOutlined />}
            onClick={loadStatus}
            loading={loading}
          >
            刷新
          </Button>
        </div>
      </motion.div>

      {loading && !status ? (
        <motion.div 
          className="space-y-6"
          initial="initial"
          animate="animate"
          variants={fadeInVariants}
        >
          {/* 实时状态骨架 */}
          <Card title="📊 实时状态" className="shadow-sm dark:bg-surface dark:border-border">
            <ResponsiveGrid gap="md">
              <SkeletonStatCard />
              <SkeletonStatCard />
              <SkeletonStatCard />
              <SkeletonStatCard />
            </ResponsiveGrid>
          </Card>

          {/* 图表骨架 */}
          <ResponsiveGrid gap="md">
            <SkeletonChart />
            <SkeletonChart />
          </ResponsiveGrid>
        </motion.div>
      ) : (
        <div className="space-y-6">
          {/* 实时状态卡片 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <Card
              title="📊 实时状态"
              className="shadow-sm dark:bg-surface dark:border-border"
              extra={
                <Space>
                  {isStale ? (
                    <Tag color="orange">⚠ 连接中断</Tag>
                  ) : status?.is_online ? (
                    <Tag color="green">实时更新</Tag>
                  ) : (
                    <Tag color="default">离线</Tag>
                  )}
                </Space>
              }
            >
              {isStale && (
                <Alert
                  message="数据可能已过期"
                  description="与服务器的连接可能中断，显示的数据可能不是最新的。系统正在尝试重新连接..."
                  type="warning"
                  showIcon
                  className="mb-4"
                />
              )}
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-4">
                  <Tag color={status?.is_online ? 'success' : 'default'} className="text-base px-4 py-1">
                    {status?.is_online ? '🟢 学习中' : '🔴 离线'}
                  </Tag>
                  {status?.last_update && (
                    <span className="text-sm text-gray-500 dark:text-textSecondary">
                      最后更新: {new Date(status.last_update).toLocaleTimeString()}
                    </span>
                  )}
                </div>
              </div>

              {/* 离线提示横幅 */}
              {status && !status.is_online && (
                <motion.div
                  className="mb-4 p-4 rounded-lg bg-gray-50 dark:bg-gray-800/50 border border-gray-200 dark:border-gray-700"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.2 }}
                >
                  <div className="flex items-center gap-3">
                    <ClockCircleOutlined className="text-gray-400 text-xl" />
                    <div>
                      <div className="font-medium text-gray-700 dark:text-text">
                        孩子当前不在学习中
                      </div>
                      <div className="text-sm text-gray-500 dark:text-textSecondary mt-1">
                        {status.last_update
                          ? `上次活动: ${new Date(status.last_update).toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}`
                          : '今日暂无学习记录'}
                        {status.session_duration > 0 && ` · 上次学习 ${formatDuration(status.session_duration)}`}
                      </div>
                    </div>
                  </div>
                </motion.div>
              )}

              <ResponsiveGrid gap="md">
                {/* 实时专注度 (1分钟) */}
                <motion.div 
                  className="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/20 rounded-lg p-4 h-full"
                  whileHover={{ scale: 1.02 }}
                  transition={{ duration: 0.15 }}
                >
                  <div className="text-gray-700 dark:text-text mb-2 font-medium">⚡ 实时专注度</div>
                  <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">
                    {status?.realtime_focus || 0}%
                  </div>
                  <div className="text-xs text-gray-500 dark:text-textSecondary mt-2">
                    最近1分钟
                  </div>
                </motion.div>

                {/* 平均专注度 (5分钟) */}
                <motion.div 
                  className="bg-gradient-to-br from-green-50 to-green-100 dark:from-green-900/20 dark:to-green-800/20 rounded-lg p-4 h-full"
                  whileHover={{ scale: 1.02 }}
                  transition={{ duration: 0.15 }}
                >
                  <div className="text-gray-700 dark:text-text mb-2 font-medium">📈 平均专注度</div>
                  <div className="text-3xl font-bold text-green-600 dark:text-green-400">
                    {status?.average_focus || 0}%
                  </div>
                  <div className="text-xs text-gray-500 dark:text-textSecondary mt-2">
                    最近5分钟
                  </div>
                </motion.div>

                {/* 当前姿态 */}
                <motion.div 
                  className="bg-gradient-to-br from-purple-50 to-purple-100 dark:from-purple-900/20 dark:to-purple-800/20 rounded-lg p-4 h-full"
                  whileHover={{ scale: 1.02 }}
                  transition={{ duration: 0.15 }}
                >
                  <div className="text-gray-700 dark:text-text mb-2 font-medium">🧘 当前姿态</div>
                  <div className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                    {status?.current_posture || '未知'}
                  </div>
                  <div className="text-xs text-gray-500 dark:text-textSecondary mt-2">
                    {status?.is_online ? '实时检测中' : '离线'}
                  </div>
                </motion.div>

                {/* 学习时长 + 进度条 */}
                <motion.div
                  className="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900/20 dark:to-orange-800/20 rounded-lg p-4 h-full"
                  whileHover={{ scale: 1.02 }}
                  transition={{ duration: 0.15 }}
                >
                  <div className="text-gray-700 dark:text-text mb-2 font-medium">⏱️ 学习时长</div>
                  <div className="text-3xl font-bold text-orange-600 dark:text-orange-400">
                    {formatDuration(status?.session_duration || 0)}
                  </div>
                  {status?.is_online && (
                    <div className="mt-3">
                      <div className="flex justify-between text-xs text-gray-500 dark:text-textSecondary mb-1">
                        <span>目标 2 小时</span>
                        <span>{Math.min(Math.round((status.session_duration / 7200) * 100), 100)}%</span>
                      </div>
                      <Progress
                        percent={Math.min(Math.round((status.session_duration / 7200) * 100), 100)}
                        showInfo={false}
                        strokeColor={status.session_duration >= 7200 ? '#52c41a' : '#fa8c16'}
                        size="small"
                      />
                    </div>
                  )}
                  {!status?.is_online && (
                    <div className="text-xs text-gray-500 dark:text-textSecondary mt-2">
                      未开始
                    </div>
                  )}
                </motion.div>
              </ResponsiveGrid>
            </Card>
          </motion.div>

          {/* 物品监控面板 */}
          {status?.is_online && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.02 }}
            >
              <ObjectDetectionPanel childId={selectedChildId || 0} />
            </motion.div>
          )}

          {/* 专注度趋势和姿态统计 */}
          {status?.is_online && (
            <ResponsiveGrid gap="md">
              {/* 专注度趋势图 */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: 0.05 }}
              >
                <Card
                  title="📉 专注度趋势 (最近5分钟)"
                  className="shadow-sm dark:bg-surface dark:border-border"
                >
                  {status.focus_trend && status.focus_trend.length > 0 ? (
                    <FocusTrendLineChart 
                      trendData={status.focus_trend}
                      averageFocus={status.average_focus || 0}
                      height={250}
                    />
                  ) : (
                    <Empty description="暂无趋势数据" />
                  )}
                </Card>
              </motion.div>

              {/* 姿态分布图 */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: 0.1 }}
              >
                <Card
                  title="📊 姿态统计 (最近5分钟)"
                  className="shadow-sm dark:bg-surface dark:border-border"
                >
                  {status.posture_distribution && Object.keys(status.posture_distribution).length > 0 ? (
                    <PostureDistributionChart 
                      distribution={status.posture_distribution}
                      height={250}
                    />
                  ) : (
                    <Empty description="暂无姿态数据" />
                  )}
                </Card>
              </motion.div>
            </ResponsiveGrid>
          )}

          {/* 异常事件时间线 + 学习进度 */}
          {status?.is_online && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.15 }}
            >
              <Card
                title="⚡ 实时异常事件"
                className="shadow-sm dark:bg-surface dark:border-border"
                extra={
                  <Tag color={status.recent_alerts.length > 0 ? 'warning' : 'success'}>
                    {status.recent_alerts.length > 0
                      ? `${status.recent_alerts.length} 条异常`
                      : '状态良好'}
                  </Tag>
                }
              >
                {status.recent_alerts && status.recent_alerts.length > 0 ? (
                  <Timeline
                    items={status.recent_alerts.slice(0, 8).map((alert) => {
                      const severityConfig: Record<string, { color: string; icon: React.ReactNode }> = {
                        high: { color: 'red', icon: <ExclamationCircleOutlined /> },
                        medium: { color: 'orange', icon: <WarningOutlined /> },
                        low: { color: 'blue', icon: <InfoCircleOutlined /> },
                      };
                      const config = severityConfig[alert.severity] || severityConfig.medium;
                      const typeLabels: Record<string, string> = {
                        head_down: '低头',
                        laying: '趴桌',
                        leave_seat: '离开座位',
                        look_around: '东张西望',
                        phone_usage: '使用手机',
                        no_face: '未检测到人脸',
                      };
                      return {
                        color: config.color,
                        dot: config.icon,
                        children: (
                          <div className="flex items-center justify-between">
                            <div>
                              <span className="font-medium dark:text-text">
                                {typeLabels[alert.type] || alert.message}
                              </span>
                              <Tag
                                color={config.color}
                                className="ml-2"
                                style={{ fontSize: '11px' }}
                              >
                                {alert.severity === 'high' ? '严重' : alert.severity === 'medium' ? '中等' : '轻微'}
                              </Tag>
                            </div>
                            <span className="text-xs text-gray-400 dark:text-textSecondary">
                              {new Date(alert.timestamp).toLocaleTimeString('zh-CN', {
                                hour: '2-digit',
                                minute: '2-digit',
                                second: '2-digit',
                              })}
                            </span>
                          </div>
                        ),
                      };
                    })}
                  />
                ) : (
                  <div className="text-center py-8">
                    <div className="text-4xl mb-3">✅</div>
                    <div className="text-gray-500 dark:text-textSecondary">
                      本次学习暂无异常事件，表现很棒！
                    </div>
                  </div>
                )}
              </Card>
            </motion.div>
          )}

          {/* 发送鼓励消息 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.2 }}
          >
            <Card
              title="💌 发送鼓励"
              className="shadow-sm dark:bg-surface dark:border-border"
            >
              <div className="space-y-4">
                <TextArea
                  value={message_text}
                  onChange={(e) => setMessageText(e.target.value)}
                  placeholder="输入鼓励的话..."
                  rows={3}
                  maxLength={200}
                  showCount
                  className="dark:bg-gray-700 dark:text-text dark:border-border"
                />
                
                <div className="flex items-center justify-between flex-wrap gap-3">
                  <div className="flex flex-wrap gap-2">
                    <span className="text-gray-600 dark:text-textSecondary mr-2">快捷消息:</span>
                    {quickMessages.map((msg) => (
                      <Button
                        key={msg}
                        size="small"
                        onClick={() => setMessageText(msg)}
                      >
                        {msg}
                      </Button>
                    ))}
                  </div>
                  
                  <Button
                    type="primary"
                    icon={<SendOutlined />}
                    onClick={sendMessage}
                    loading={sending}
                    disabled={!message_text.trim()}
                  >
                    发送
                  </Button>
                </div>
              </div>
            </Card>
          </motion.div>

          {/* 消息历史 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.25 }}
          >
            <Card
              title="📝 消息历史"
              className="shadow-sm dark:bg-surface dark:border-border"
            >
              {loadingMessages ? (
                <SkeletonList items={5} />
              ) : messages.length === 0 ? (
                <Empty description="暂无消息记录" />
              ) : (
                <List
                  dataSource={messages}
                  renderItem={(msg) => (
                    <List.Item>
                      <List.Item.Meta
                        title={
                          <div className="flex items-center justify-between">
                            <span className="text-gray-800 dark:text-text">{msg.content}</span>
                            <Tag color={msg.is_read ? 'success' : 'default'}>
                              {msg.is_read ? '已读' : '未读'}
                            </Tag>
                          </div>
                        }
                        description={
                          <span className="text-gray-500 dark:text-textSecondary">
                            {formatDateTime(msg.created_at)}
                          </span>
                        }
                      />
                    </List.Item>
                  )}
                />
              )}
            </Card>
          </motion.div>
        </div>
      )}
    </div>
  );
};

export default Monitor;
