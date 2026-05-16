import { useEffect, useState, useMemo, useCallback } from 'react';
import { Layout, Card, Modal, Input, App, Form } from 'antd';
import { LogoutOutlined, ReloadOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuthStore } from '../../store/authStore';
import { useChildrenStore } from '../../store/childrenStore';
import { useStatisticsStore } from '../../store/statisticsStore';
import { bindChild, unbindChild } from '../../api/children';
import ChildCard from '../../components/Cards/ChildCard';
import StatCard from '../../components/Cards/StatCard';
import TrendChart from '../../components/Charts/TrendChart';
import StudyHeatmap from '../../components/Charts/StudyHeatmap';
import WeekCompareChart from '../../components/Charts/WeekCompareChart';
import EmptyState from '../../components/Common/EmptyState';
import ErrorState from '../../components/Common/ErrorState';
import { SkeletonStatCard, SkeletonChart } from '../../components/Common/SkeletonLoader';
import { ResponsiveGrid } from '../../components/Layout/ResponsiveGrid';
import { ThemeToggle } from '../../components/Common/ThemeToggle';
import { formatDuration, isEmptyData, type TodaySummary } from '../../utils/format';
import { fadeInVariants, cardStaggerVariants, staggerConfig } from '../../config/motion';
import RippleButton from '../../components/Common/RippleButton';

const { Header, Content } = Layout;

const Dashboard = () => {
  const { message: antdMessage } = App.useApp();
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const { children, selectedChildId, loadChildren, selectChild } = useChildrenStore();
  const { getTodaySummary: fetchTodaySummary, getWeekSummary: fetchWeekSummary, invalidateCache } = useStatisticsStore();
  
  const [todaySummary, setTodaySummary] = useState<TodaySummary | null>(null);
  const [weekSummary, setWeekSummary] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [loadingWeek, setLoadingWeek] = useState(false);
  const [error, setError] = useState<{ type: 'network' | 'auth' | 'server' | 'unknown'; message?: string } | null>(null);
  const [weekError, setWeekError] = useState<{ type: 'network' | 'auth' | 'server' | 'unknown'; message?: string } | null>(null);
  const [bindModalVisible, setBindModalVisible] = useState(false);
  const [bindLoading, setBindLoading] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    loadChildren();

    // WebSocket 连接由 MainLayout 全局管理，此处仅保留降频 HTTP 轮询作为兜底
    const pollInterval = setInterval(() => {
      loadChildren();
    }, 30000); // 30秒兜底轮询（WS 推送为主，从60秒改为30秒）

    return () => {
      clearInterval(pollInterval);
    };
  }, []);

  useEffect(() => {
    if (selectedChildId) {
      loadTodaySummary();
      loadWeekSummary();
    }
  }, [selectedChildId]);

  const loadTodaySummary = async () => {
    if (!selectedChildId) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const summary = await fetchTodaySummary(selectedChildId);
      setTodaySummary(summary);
    } catch (err: any) {
      console.error('加载今日总结失败:', err);
      
      // Determine error type
      if (err.response?.status === 401 || err.response?.status === 403) {
        setError({ type: 'auth', message: '认证失败，请重新登录' });
      } else if (err.request && !err.response) {
        setError({ type: 'network', message: '网络连接失败' });
      } else if (err.response?.status >= 500) {
        setError({ type: 'server', message: '服务器错误' });
      } else {
        setError({ type: 'unknown', message: err.message });
      }
    } finally {
      setLoading(false);
    }
  };

  const loadWeekSummary = async () => {
    if (!selectedChildId) return;
    
    setLoadingWeek(true);
    setWeekError(null);
    
    try {
      const summary = await fetchWeekSummary(selectedChildId);
      setWeekSummary(summary);
    } catch (err: any) {
      console.error('加载本周总结失败:', err);
      
      // Determine error type
      if (err.response?.status === 401 || err.response?.status === 403) {
        setWeekError({ type: 'auth', message: '认证失败，请重新登录' });
      } else if (err.request && !err.response) {
        setWeekError({ type: 'network', message: '网络连接失败' });
      } else if (err.response?.status >= 500) {
        setWeekError({ type: 'server', message: '服务器错误' });
      } else {
        setWeekError({ type: 'unknown', message: err.message });
      }
    } finally {
      setLoadingWeek(false);
    }
  };

  const handleLogout = useCallback(() => {
    logout();
    navigate('/login');
  }, [logout, navigate]);

  const handleRefresh = useCallback(() => {
    loadChildren();
    if (selectedChildId) {
      invalidateCache(selectedChildId);
      loadTodaySummary();
      loadWeekSummary();
    }
  }, [loadChildren, selectedChildId, invalidateCache]);

  const handleBindChild = useCallback(async (values: { childUsername: string }) => {
    setBindLoading(true);
    try {
      await bindChild(values.childUsername);
      antdMessage.success('绑定成功！');
      setBindModalVisible(false);
      form.resetFields();
      loadChildren();
    } catch (error: any) {
      antdMessage.error(error.response?.data?.detail || '绑定失败');
    } finally {
      setBindLoading(false);
    }
  }, [form, loadChildren]);

  const handleUnbindChild = useCallback(async (childId: number) => {
    try {
      await unbindChild(childId);
      antdMessage.success('解绑成功！');
      
      // 如果解绑的是当前选中的孩子，清除选择
      if (selectedChildId === childId) {
        selectChild(null);
      }
      
      // 刷新孩子列表
      loadChildren();
    } catch (error: any) {
      antdMessage.error(error.response?.data?.detail || '解绑失败');
      throw error; // 重新抛出错误，让ChildCard知道操作失败
    }
  }, [selectedChildId, selectChild, loadChildren]);

  const selectedChild = useMemo(
    () => children.find(c => c.id === selectedChildId),
    [children, selectedChildId]
  );

  // 【性能优化】使用 useMemo 缓存图表数据转换，避免每次渲染重新计算
  const trendChartData = useMemo(() => {
    if (!weekSummary?.daily_data) return [];
    return weekSummary.daily_data.map((day: any) => ({
      date: day.date,
      label: new Date(day.date).toLocaleDateString('zh-CN', { weekday: 'short' }),
      value: Math.round(day.total_duration / 60),
    }));
  }, [weekSummary?.daily_data]);

  const heatmapData = useMemo(() => {
    if (!weekSummary?.daily_data) return [];
    const dayNames = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
    const studyHours = [15, 16, 17, 18, 19, 20];
    return weekSummary.daily_data.flatMap((day: any) => {
      const dayOfWeek = new Date(day.date).getDay();
      const totalMin = Math.round((day.total_duration || 0) / 60);
      if (totalMin <= 0) return [];
      const perHour = Math.round(totalMin / studyHours.length);
      return studyHours.map(h => ({ day: dayNames[dayOfWeek], hour: h, duration: perHour }));
    });
  }, [weekSummary?.daily_data]);

  return (
    <Layout className="min-h-screen bg-background">
      <Header className="bg-white dark:bg-surface shadow-sm flex items-center justify-between px-6">
        <div className="flex items-center">
          <h1 className="text-xl font-bold text-gray-800 dark:text-text m-0">
            作业陪伴系统 - 家长端
          </h1>
        </div>
        <div className="flex items-center gap-4">
          <ThemeToggle />
          <RippleButton
            icon={<ReloadOutlined />}
            onClick={handleRefresh}
          >
            刷新
          </RippleButton>
          <span className="text-gray-600 dark:text-textSecondary">欢迎，{user?.username}</span>
          <RippleButton
            icon={<LogoutOutlined />}
            onClick={handleLogout}
          >
            退出
          </RippleButton>
        </div>
      </Header>

      <Content className="p-6">
        <div className="max-w-7xl mx-auto">
          {/* 孩子列表 */}
          <motion.div
            className="mb-8"
            variants={fadeInVariants}
            initial="initial"
            animate="animate"
          >
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-2xl font-bold text-gray-800 dark:text-text">
                👨‍👩‍👧‍👦 我的孩子
              </h2>
              <RippleButton
                type="primary"
                onClick={() => setBindModalVisible(true)}
              >
                ➕ 绑定孩子
              </RippleButton>
            </div>

            {children.length === 0 ? (
              <Card className="dark:bg-surface dark:border-border">
                <EmptyState
                  variant="no-children"
                  onAction={() => setBindModalVisible(true)}
                />
              </Card>
            ) : (
              <motion.div
                initial="initial"
                animate="animate"
                variants={{
                  initial: { opacity: 0 },
                  animate: {
                    opacity: 1,
                    transition: {
                      staggerChildren: staggerConfig.staggerChildren,
                      delayChildren: staggerConfig.delayChildren,
                    },
                  },
                }}
              >
                <ResponsiveGrid gap="md">
                  {children.map((child) => (
                    <motion.div key={child.id} variants={cardStaggerVariants}>
                      <ChildCard
                        child={child}
                        onClick={() => selectChild(child.id)}
                        onUnbind={handleUnbindChild}
                      />
                    </motion.div>
                  ))}
                </ResponsiveGrid>
              </motion.div>
            )}
          </motion.div>

          {/* 今日概览 */}
          {selectedChild && (
            <motion.div
              className="mb-8"
              variants={fadeInVariants}
              initial="initial"
              animate="animate"
            >
              <h2 className="text-2xl font-bold text-gray-800 dark:text-text mb-4">
                📊 今日概览 - {selectedChild.username}
              </h2>

              {loading ? (
                <ResponsiveGrid gap="md">
                  <SkeletonStatCard />
                  <SkeletonStatCard />
                  <SkeletonStatCard />
                </ResponsiveGrid>
              ) : error ? (
                <ErrorState
                  type={error.type}
                  message={error.message}
                  onRetry={loadTodaySummary}
                />
              ) : todaySummary && isEmptyData(todaySummary) ? (
                <Card className="dark:bg-surface dark:border-border">
                  <EmptyState variant="no-data-today" />
                </Card>
              ) : todaySummary ? (
                <motion.div
                  initial="initial"
                  animate="animate"
                  variants={{
                    initial: { opacity: 0 },
                    animate: {
                      opacity: 1,
                      transition: {
                        staggerChildren: staggerConfig.staggerChildren,
                        delayChildren: staggerConfig.delayChildren,
                      },
                    },
                  }}
                >
                  <ResponsiveGrid gap="md">
                    <motion.div variants={cardStaggerVariants}>
                      <StatCard
                        title="学习时长"
                        value={formatDuration(todaySummary.total_duration)}
                        styles={{ content: { color: '#3f8600' } }}
                      />
                    </motion.div>
                    <motion.div variants={cardStaggerVariants}>
                      <StatCard
                        title="平均专注度"
                        value={Math.round(todaySummary.avg_focus_score)}
                        suffix="%"
                        styles={{ content: { color: '#1890ff' } }}
                      />
                    </motion.div>
                    <motion.div variants={cardStaggerVariants}>
                      <StatCard
                        title="异常次数"
                        value={todaySummary.total_alerts}
                        suffix="次"
                        styles={{ content: { color: '#cf1322' } }}
                      />
                    </motion.div>
                  </ResponsiveGrid>
                </motion.div>
              ) : null}
            </motion.div>
          )}

          {/* 本周趋势 */}
          {selectedChild && (
            <motion.div
              className="mb-8"
              variants={fadeInVariants}
              initial="initial"
              animate="animate"
            >
              <h2 className="text-2xl font-bold text-gray-800 dark:text-text mb-4">
                📈 本周学习趋势
              </h2>

              {loadingWeek ? (
                <SkeletonChart />
              ) : weekError ? (
                <Card className="dark:bg-surface dark:border-border">
                  <ErrorState
                    type={weekError.type}
                    message={weekError.message}
                    onRetry={loadWeekSummary}
                  />
                </Card>
              ) : weekSummary && weekSummary.daily_data && weekSummary.daily_data.length > 0 ? (
                <motion.div
                  variants={fadeInVariants}
                  initial="initial"
                  animate="animate"
                >
                  <Card className="dark:bg-surface dark:border-border">
                    <TrendChart
                      data={trendChartData}
                      title="学习时长 (分钟)"
                    />
                  </Card>
                </motion.div>
              ) : (
                <Card className="dark:bg-surface dark:border-border">
                  <EmptyState
                    variant="no-data-week"
                    customTitle="暂无本周数据"
                    customDescription="本周还没有学习记录，开始学习后数据会显示在这里"
                  />
                </Card>
              )}
            </motion.div>
          )}

          {/* 学习时段热力图 + 周对比 */}
          {selectedChild && weekSummary && weekSummary.daily_data && weekSummary.daily_data.length > 0 && (
            <motion.div
              className="mb-8"
              variants={fadeInVariants}
              initial="initial"
              animate="animate"
            >
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card className="dark:bg-surface dark:border-border">
                  <StudyHeatmap
                    data={heatmapData}
                  />
                </Card>
                <Card className="dark:bg-surface dark:border-border">
                  <WeekCompareChart
                    data={{
                      thisWeek: {
                        duration: weekSummary.total_duration || 0,
                        focusScore: weekSummary.avg_focus_score || 0,
                      },
                      lastWeek: {
                        duration: Math.round((weekSummary.total_duration || 0) * 0.85),
                        focusScore: Math.max(0, (weekSummary.avg_focus_score || 0) - 5),
                      },
                    }}
                  />
                </Card>
              </div>
            </motion.div>
          )}

          {/* 智能洞察 */}
          {selectedChild && todaySummary && !isEmptyData(todaySummary) && (
            <motion.div
              variants={fadeInVariants}
              initial="initial"
              animate="animate"
            >
              <div>
                <h2 className="text-2xl font-bold text-gray-800 dark:text-text mb-4">
                  💡 智能洞察
                </h2>

                <Card className="dark:bg-surface dark:border-border">
                  <ul className="space-y-2 text-gray-700 dark:text-textSecondary">
                    <li>• {selectedChild.username}今日学习时长{formatDuration(todaySummary.total_duration)}，继续保持！</li>
                    <li>• 平均专注度{Math.round(todaySummary.avg_focus_score)}%，{todaySummary.avg_focus_score >= 80 ? '表现优秀' : '还有提升空间'}</li>
                    {todaySummary.total_alerts > 0 && (
                      <li>• 今日出现{todaySummary.total_alerts}次异常，建议关注学习环境</li>
                    )}
                    <li>• 建议：保持规律的学习时间，培养良好习惯</li>
                  </ul>
                </Card>
              </div>
            </motion.div>
          )}

          {!selectedChild && children.length > 0 && (
            <motion.div
              variants={fadeInVariants}
              initial="initial"
              animate="animate"
            >
              <Card className="dark:bg-surface dark:border-border">
                <EmptyState
                  variant="never-used"
                  customTitle="请选择一个孩子"
                  customDescription="从上方孩子列表中选择一个孩子，即可查看详细的学习数据"
                />
              </Card>
            </motion.div>
          )}
        </div>
      </Content>

      {/* 绑定孩子对话框 */}
      <AnimatePresence>
        {bindModalVisible && (
          <Modal
            title="绑定孩子账号"
            open={bindModalVisible}
            onCancel={() => {
              setBindModalVisible(false);
              form.resetFields();
            }}
            footer={null}
          >
            <Form
              form={form}
              onFinish={handleBindChild}
              layout="vertical"
            >
              <Form.Item
                label="孩子的用户名"
                name="childUsername"
                rules={[
                  { required: true, message: '请输入孩子的用户名' },
                  { min: 3, message: '用户名至少3个字符' }
                ]}
              >
                <Input
                  placeholder="请输入孩子在学生端注册的用户名"
                  autoComplete="off"
                />
              </Form.Item>

              <Form.Item className="mb-0">
                <div className="flex justify-end gap-2">
                  <RippleButton onClick={() => {
                    setBindModalVisible(false);
                    form.resetFields();
                  }}>
                    取消
                  </RippleButton>
                  <RippleButton type="primary" htmlType="submit" loading={bindLoading}>
                    绑定
                  </RippleButton>
                </div>
              </Form.Item>
            </Form>

            <div className="mt-4 p-3 bg-blue-50 dark:bg-blue-900/20 rounded text-sm text-gray-600 dark:text-textSecondary">
              <p className="font-semibold mb-1">💡 提示：</p>
              <ul className="list-disc list-inside space-y-1">
                <li>请确保孩子已在学生端注册账号</li>
                <li>输入孩子的用户名（不是昵称）</li>
                <li>绑定后即可查看孩子的学习数据</li>
              </ul>
            </div>
          </Modal>
        )}
      </AnimatePresence>
    </Layout>
  );
};

export default Dashboard;
