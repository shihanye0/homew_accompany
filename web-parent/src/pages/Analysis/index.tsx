import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { Card, Select, Button, Progress, Tag, List, Badge, App } from 'antd';
import { DownloadOutlined, ReloadOutlined, BulbOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import { useChildrenStore } from '../../store/childrenStore';
import { useStatisticsStore } from '../../store/statisticsStore';
import { getChildBehaviorAnalysis, getChildAchievements, getChildAISuggestions } from '../../api/children';
import TrendChart from '../../components/Charts/TrendChart';
import ObjectStatsChart from './ObjectStats';
import FocusChart from '../../components/Charts/FocusChart';
import BehaviorPieChart from '../../components/Charts/BehaviorPieChart';
import RadarChart from '../../components/Charts/RadarChart';
import ResponsiveChart from '../../components/Charts/ResponsiveChart';
import * as echarts from 'echarts';
import EmptyState from '../../components/Common/EmptyState';
import ErrorState from '../../components/Common/ErrorState';
import { SkeletonStatCard, SkeletonChart } from '../../components/Common/SkeletonLoader';
import { ResponsiveGrid, CustomGrid } from '../../components/Layout/ResponsiveGrid';
import { ThemeToggle } from '../../components/Common/ThemeToggle';
import { isEmptyWeekData, type WeekSummary } from '../../utils/format';
import { fadeInVariants } from '../../config/motion';

const { Option } = Select;

const Analysis: React.FC = () => {
  const { message } = App.useApp();
  const getSelectedChild = useChildrenStore((state) => state.getSelectedChild);
  const childrenLoading = useChildrenStore((state) => state.isLoading);
  const childrenList = useChildrenStore((state) => state.children);
  const selectedChild = getSelectedChild();
  const { getWeekSummary: fetchWeekSummary } = useStatisticsStore();
  
  const [summary, setSummary] = useState<WeekSummary | null>(null);
  const [behaviorAnalysis, setBehaviorAnalysis] = useState<any>(null);
  const [achievements, setAchievements] = useState<any>(null);
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<{ type: 'network' | 'auth' | 'server' | 'unknown'; message?: string } | null>(null);
  const [timeRange, setTimeRange] = useState('week');
  const [compareWith, setCompareWith] = useState('last_week');

  // 加载数据
  const loadData = useCallback(async () => {
    if (!selectedChild) return;

    setLoading(true);
    setError(null);
    
    try {
      // 使用allSettled避免单个API失败导致整页空白
      const results = await Promise.allSettled([
        fetchWeekSummary(selectedChild.id),
        getChildBehaviorAnalysis(selectedChild.id, 7),
        getChildAchievements(selectedChild.id),
        getChildAISuggestions(selectedChild.id)
      ]);
      
      const [summaryResult, behaviorResult, achievementsResult, suggestionsResult] = results;
      
      if (summaryResult.status === 'fulfilled') {
        setSummary(summaryResult.value);
      }
      if (behaviorResult.status === 'fulfilled') {
        const behaviorData = (behaviorResult.value as any);
        // 处理嵌套的data结构: {status: "success", data: {...}}
        setBehaviorAnalysis(behaviorData.data || behaviorData);
      }
      if (achievementsResult.status === 'fulfilled') {
        const achievementsData = (achievementsResult.value as any);
        // 处理嵌套的data结构: {status: "success", data: {...}}
        setAchievements(achievementsData.data || achievementsData);
      }
      if (suggestionsResult.status === 'fulfilled') {
        const suggestionsData = (suggestionsResult.value as any);
        // 处理嵌套的data结构: {status: "success", data: [...]} 或直接返回数组
        setSuggestions(suggestionsData.data || suggestionsData);
      }
      
      // 如果所有请求都失败，才显示错误
      const allFailed = results.every(r => r.status === 'rejected');
      if (allFailed) {
        const firstError = (results[0] as PromiseRejectedResult).reason;
        if (firstError?.response?.status === 401 || firstError?.response?.status === 403) {
          setError({ type: 'auth', message: '认证失败，请重新登录' });
        } else if (firstError?.request && !firstError?.response) {
          setError({ type: 'network', message: '网络连接失败' });
        } else if (firstError?.response?.status >= 500) {
          setError({ type: 'server', message: '服务器错误' });
        } else {
          setError({ type: 'unknown', message: firstError?.message });
        }
      }
    } catch (err: any) {
      console.error('加载数据失败:', err);
      setError({ type: 'unknown', message: err.message });
    } finally {
      setLoading(false);
    }
  }, [selectedChild, fetchWeekSummary]);

  useEffect(() => {
    loadData();
  }, [loadData, timeRange]);

  // 导出 PDF
  const exportPDF = useCallback(() => {
    message.info('PDF 导出功能开发中...');
  }, []);

  // 导出 Excel
  const exportExcel = useCallback(() => {
    message.info('Excel 导出功能开发中...');
  }, []);

  // 计算统计数据（必须在 early return 之前调用，保证 hooks 顺序一致）
  const stats = useMemo(() => {
    if (!summary) {
      return {
        totalHours: 0,
        totalMinutes: 0,
        avgDailyHours: 0,
        avgDailyMinutes: 0,
        targetProgress: 0,
        bestDay: null,
        worstDay: null,
      };
    }

    const totalHours = Math.floor(summary.total_duration / 3600);
    const totalMinutes = Math.floor((summary.total_duration % 3600) / 60);
    const avgDailyDuration = summary.daily_data.length > 0
      ? summary.total_duration / summary.daily_data.length
      : 0;
    const avgDailyHours = Math.floor(avgDailyDuration / 3600);
    const avgDailyMinutes = Math.floor((avgDailyDuration % 3600) / 60);
    const targetHours = 2;
    const targetProgress = (avgDailyDuration / (targetHours * 3600)) * 100;

    const bestDay = summary.daily_data.reduce((best, day) => 
      day.avg_focus_score > (best?.avg_focus_score || 0) ? day : best
    , summary.daily_data[0]);
    
    const worstDay = summary.daily_data.reduce((worst, day) => 
      day.avg_focus_score < (worst?.avg_focus_score || 100) ? day : worst
    , summary.daily_data[0]);

    return {
      totalHours,
      totalMinutes,
      avgDailyHours,
      avgDailyMinutes,
      targetProgress,
      bestDay,
      worstDay,
    };
  }, [summary]);

  // 图表数据转换
  const chartData = useMemo(() => {
    const focusTrendData = summary?.daily_data.map(day => ({
      date: day.date,
      label: new Date(day.date).toLocaleDateString('zh-CN', { weekday: 'short' }),
      value: Math.round(day.avg_focus_score),
    })) ?? [];

    const behaviorTrendData = behaviorAnalysis?.daily_trend?.map(
      (item: { date: string; count: number }) => ({
        date: item.date,
        label: new Date(item.date).toLocaleDateString('zh-CN', { weekday: 'short' }),
        value: item.count,
      })
    ) ?? [];

    const typeDistribution: Record<string, number> =
      behaviorAnalysis?.type_distribution ?? {};

    return { focusTrendData, behaviorTrendData, typeDistribution };
  }, [summary, behaviorAnalysis]);

  // 异常行为类型饼图配置
  const behaviorPieOption = useMemo(() => {
    const entries = Object.entries(chartData.typeDistribution);
    if (entries.length === 0) return null;

    const colorMap: Record<string, string> = {
      '低头': '#faad14',
      '趴桌': '#f5222d',
      '东张西望': '#1890ff',
      '看向别处': '#722ed1',
      '摸脸': '#13c2c2',
      '使用手机': '#ff4d4f',
      '离开座位': '#fa541c',
      '未检测到人脸': '#d9d9d9',
    };

    const pieData = entries.map(([name, value]) => ({
      name,
      value,
      itemStyle: { color: colorMap[name] || '#1890ff' },
    }));

    return {
      tooltip: { trigger: 'item', formatter: '{b}: {c}次 ({d}%)' },
      legend: { orient: 'vertical', right: '5%', top: 'center' },
      animation: true,
      animationDuration: 400,
      animationEasing: 'cubicOut',
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: true,
        itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
        label: { show: true, formatter: '{b}\n{d}%' },
        data: pieData,
      }],
    } as echarts.EChartsOption;
  }, [chartData.typeDistribution]);

  if (childrenLoading || (childrenList.length === 0 && !selectedChild)) {
    return (
      <div className="p-6 space-y-6">
        <Card title="📊 本周统计" className="shadow-sm dark:bg-surface dark:border-border">
          <ResponsiveGrid gap="md">
            <SkeletonStatCard />
            <SkeletonStatCard />
            <SkeletonStatCard />
            <SkeletonStatCard />
          </ResponsiveGrid>
        </Card>
        <SkeletonChart />
      </div>
    );
  }

  if (!selectedChild) {
    return (
      <motion.div
        className="p-6"
        initial="initial"
        animate="animate"
        variants={fadeInVariants}
      >
        <Card className="dark:bg-surface dark:border-border">
          <EmptyState
            variant="never-used"
            customTitle="请先选择一个孩子"
            customDescription="从首页选择一个孩子,即可查看详细的学习分析"
          />
        </Card>
      </motion.div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* 页面标题和操作 */}
      <motion.div 
        className="flex items-center justify-between flex-wrap gap-4"
        initial="initial"
        animate="animate"
        variants={fadeInVariants}
      >
        <div>
          <h1 className="text-2xl font-bold text-gray-800 dark:text-text">
            📊 深度分析 - {selectedChild.nickname || selectedChild.username}
          </h1>
          <p className="text-gray-500 dark:text-textSecondary mt-1">全面了解学习表现和趋势</p>
        </div>
        <div className="flex space-x-2 flex-wrap gap-2">
          <Select
            value={timeRange}
            onChange={setTimeRange}
            style={{ width: 120 }}
            className="dark:bg-surface"
          >
            <Option value="week">本周</Option>
            <Option value="month">本月</Option>
            <Option value="custom">自定义</Option>
          </Select>
          <Select
            value={compareWith}
            onChange={setCompareWith}
            style={{ width: 120 }}
            className="dark:bg-surface"
          >
            <Option value="last_week">上周</Option>
            <Option value="last_month">上月</Option>
            <Option value="none">不对比</Option>
          </Select>
          <Button icon={<DownloadOutlined />} onClick={exportPDF}>
            PDF
          </Button>
          <Button icon={<DownloadOutlined />} onClick={exportExcel}>
            Excel
          </Button>
          <Button icon={<ReloadOutlined />} onClick={loadData} loading={loading}>
            刷新
          </Button>
          <ThemeToggle />
        </div>
      </motion.div>

      {loading && !summary ? (
        <motion.div
          initial="initial"
          animate="animate"
          variants={fadeInVariants}
          className="space-y-6"
        >
          <Card title="📊 本周统计" className="shadow-sm dark:bg-surface dark:border-border">
            <ResponsiveGrid gap="md">
              <SkeletonStatCard />
              <SkeletonStatCard />
              <SkeletonStatCard />
              <SkeletonStatCard />
            </ResponsiveGrid>
          </Card>
          <SkeletonChart />
          <SkeletonChart />
        </motion.div>
      ) : error ? (
        <motion.div
          initial="initial"
          animate="animate"
          variants={fadeInVariants}
        >
          <ErrorState
            type={error.type}
            message={error.message}
            onRetry={loadData}
          />
        </motion.div>
      ) : summary && isEmptyWeekData(summary) ? (
        <motion.div
          initial="initial"
          animate="animate"
          variants={fadeInVariants}
        >
          <Card className="dark:bg-surface dark:border-border">
            <EmptyState variant="no-data-week" />
          </Card>
        </motion.div>
      ) : summary ? (
        <div className="space-y-6">
          {/* 学习时长分析 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <Card title="📈 学习时长分析" className="shadow-sm dark:bg-surface dark:border-border">
              <div className="space-y-4">
                <ResponsiveGrid>
                  <motion.div 
                    className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4"
                    whileHover={{ scale: 1.02 }}
                    transition={{ duration: 0.15 }}
                  >
                    <div className="text-gray-600 dark:text-textSecondary mb-2">本周总时长</div>
                    <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">
                      {stats.totalHours}h {stats.totalMinutes}m
                    </div>
                    <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                      本周总计
                    </div>
                  </motion.div>

                  <motion.div 
                    className="bg-green-50 dark:bg-green-900/20 rounded-lg p-4"
                    whileHover={{ scale: 1.02 }}
                    transition={{ duration: 0.15 }}
                  >
                    <div className="text-gray-600 dark:text-textSecondary mb-2">日均时长</div>
                    <div className="text-3xl font-bold text-green-600 dark:text-green-400">
                      {stats.avgDailyHours}h {stats.avgDailyMinutes}m
                    </div>
                    <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                      目标: 2h
                    </div>
                  </motion.div>

                  <motion.div 
                    className="bg-purple-50 dark:bg-purple-900/20 rounded-lg p-4"
                    whileHover={{ scale: 1.02 }}
                    transition={{ duration: 0.15 }}
                  >
                    <div className="text-gray-600 dark:text-textSecondary mb-2">目标达成</div>
                    <Progress
                      type="circle"
                      percent={Math.min(Math.round(stats.targetProgress), 100)}
                      size={80}
                      strokeColor={stats.targetProgress >= 100 ? '#52c41a' : '#1890ff'}
                    />
                    <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                      {stats.targetProgress >= 100 ? '✅ 已达成' : '继续加油'}
                    </div>
                  </motion.div>
                </ResponsiveGrid>

                {/* 趋势图表 */}
                {summary && summary.daily_data.length > 0 && (
                  <motion.div 
                    className="mt-6"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.2 }}
                  >
                    <TrendChart 
                      data={summary.daily_data.map(day => ({
                        date: day.date,
                        label: new Date(day.date).toLocaleDateString('zh-CN', { weekday: 'short' }),
                        value: Math.round(day.total_duration / 3600 * 10) / 10, // 转换为小时
                      }))}
                    />
                  </motion.div>
                )}
              </div>
            </Card>
          </motion.div>

          {/* 专注度分析 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.05 }}
          >
            <Card title="🎯 专注度分析" className="shadow-sm dark:bg-surface dark:border-border">
              <div className="space-y-4">
                <ResponsiveGrid>
                  <motion.div 
                    className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4"
                    whileHover={{ scale: 1.02 }}
                    transition={{ duration: 0.15 }}
                  >
                    <div className="text-gray-600 dark:text-textSecondary mb-2">平均专注度</div>
                    <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">
                      {summary?.avg_focus_score.toFixed(0) || 0}%
                    </div>
                    <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                      本周平均
                    </div>
                  </motion.div>

                  <motion.div 
                    className="bg-green-50 dark:bg-green-900/20 rounded-lg p-4"
                    whileHover={{ scale: 1.02 }}
                    transition={{ duration: 0.15 }}
                  >
                    <div className="text-gray-600 dark:text-textSecondary mb-2">最佳时段</div>
                    <div className="text-xl font-bold text-green-600 dark:text-green-400">
                      {stats.bestDay ? new Date(stats.bestDay.date).toLocaleDateString('zh-CN', { weekday: 'short' }) : '-'}
                    </div>
                    <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                      平均 {stats.bestDay?.avg_focus_score.toFixed(0) || 0}%
                    </div>
                  </motion.div>

                  <motion.div 
                    className="bg-orange-50 dark:bg-orange-900/20 rounded-lg p-4"
                    whileHover={{ scale: 1.02 }}
                    transition={{ duration: 0.15 }}
                  >
                    <div className="text-gray-600 dark:text-textSecondary mb-2">需改进时段</div>
                    <div className="text-xl font-bold text-orange-600 dark:text-orange-400">
                      {stats.worstDay ? new Date(stats.worstDay.date).toLocaleDateString('zh-CN', { weekday: 'short' }) : '-'}
                    </div>
                    <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                      平均 {stats.worstDay?.avg_focus_score.toFixed(0) || 0}%
                    </div>
                  </motion.div>
                </ResponsiveGrid>

                {/* 专注度仪表盘 + 趋势图 */}
                {(chartData.focusTrendData.length > 0 || summary) && (
                  <motion.div
                    className="mt-6"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.2 }}
                  >
                    <CustomGrid cols={{ mobile: 1, tablet: 1, desktop: 2, wide: 2 }} gap="md">
                      <div>
                        <h4 className="text-sm font-medium text-gray-500 dark:text-textSecondary mb-2">
                          本周平均专注度
                        </h4>
                        <FocusChart value={summary?.avg_focus_score ?? 0} height={200} />
                      </div>
                      <div>
                        <h4 className="text-sm font-medium text-gray-500 dark:text-textSecondary mb-2">
                          每日专注度趋势
                        </h4>
                        {chartData.focusTrendData.length > 0 ? (
                          <TrendChart data={chartData.focusTrendData} seriesName="专注度 (%)" />
                        ) : (
                          <div className="text-center text-gray-400 dark:text-textSecondary py-8">暂无趋势数据</div>
                        )}
                      </div>
                    </CustomGrid>
                  </motion.div>
                )}
              </div>
            </Card>
          </motion.div>

          {/* 异常行为分析 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.1 }}
          >
            <Card title="⚠️ 异常行为分析" className="shadow-sm dark:bg-surface dark:border-border">
              {behaviorAnalysis && behaviorAnalysis.total_count > 0 ? (
                <div className="space-y-4">
                  <ResponsiveGrid>
                    <motion.div 
                      className="bg-orange-50 dark:bg-orange-900/20 rounded-lg p-4"
                      whileHover={{ scale: 1.02 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="text-gray-600 dark:text-textSecondary mb-2">异常行为总数</div>
                      <div className="text-3xl font-bold text-orange-600 dark:text-orange-400">
                        {behaviorAnalysis.total_count}
                      </div>
                      <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                        最近{behaviorAnalysis.period_days}天
                      </div>
                    </motion.div>

                    <motion.div 
                      className="bg-red-50 dark:bg-red-900/20 rounded-lg p-4"
                      whileHover={{ scale: 1.02 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="text-gray-600 dark:text-textSecondary mb-2">最常见行为</div>
                      <div className="text-xl font-bold text-red-600 dark:text-red-400">
                        {behaviorAnalysis.top_behaviors[0]?.type || '-'}
                      </div>
                      <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                        {behaviorAnalysis.top_behaviors[0]?.count || 0}次 ({behaviorAnalysis.top_behaviors[0]?.percentage || 0}%)
                      </div>
                    </motion.div>

                    <motion.div 
                      className="bg-yellow-50 dark:bg-yellow-900/20 rounded-lg p-4"
                      whileHover={{ scale: 1.02 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="text-gray-600 dark:text-textSecondary mb-2">行为类型</div>
                      <div className="text-3xl font-bold text-yellow-600 dark:text-yellow-400">
                        {Object.keys(behaviorAnalysis.type_distribution).length}
                      </div>
                      <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                        种不同类型
                      </div>
                    </motion.div>
                  </ResponsiveGrid>

                  {/* Top 5 异常行为 */}
                  <motion.div 
                    className="mt-6"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.3 }}
                  >
                    <h4 className="text-lg font-semibold mb-3 dark:text-text">Top 5 异常行为</h4>
                    <List
                      dataSource={behaviorAnalysis.top_behaviors}
                      renderItem={(item: any, index: number) => (
                        <List.Item className="dark:border-border">
                          <div className="flex items-center justify-between w-full">
                            <div className="flex items-center space-x-3">
                              <Badge count={index + 1} style={{ backgroundColor: '#52c41a' }} />
                              <span className="font-medium dark:text-text">{item.type}</span>
                            </div>
                            <div className="flex items-center space-x-4">
                              <span className="text-gray-600 dark:text-textSecondary">{item.count}次</span>
                              <span className="text-gray-500 dark:text-textSecondary">({item.percentage}%)</span>
                              <span className="text-gray-400 dark:text-textSecondary">平均{item.avg_duration.toFixed(1)}秒</span>
                            </div>
                          </div>
                        </List.Item>
                      )}
                    />
                  </motion.div>

                  {/* 异常行为图表区：饼图 + 每日趋势 */}
                  {(chartData.behaviorTrendData.length > 0 || behaviorPieOption) && (
                    <motion.div
                      className="mt-6"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.4, delay: 0.4 }}
                    >
                      <CustomGrid cols={{ mobile: 1, tablet: 1, desktop: 2, wide: 2 }} gap="md">
                        {behaviorPieOption && (
                          <div>
                            <h4 className="text-lg font-semibold mb-3 dark:text-text">行为类型分布</h4>
                            <ResponsiveChart
                              data={Object.entries(chartData.typeDistribution)}
                              baseOption={behaviorPieOption}
                            />
                          </div>
                        )}
                        {chartData.behaviorTrendData.length > 0 && (
                          <div>
                            <h4 className="text-lg font-semibold mb-3 dark:text-text">每日异常趋势</h4>
                            <TrendChart data={chartData.behaviorTrendData} seriesName="异常次数" />
                          </div>
                        )}
                      </CustomGrid>
                    </motion.div>
                  )}
                </div>
              ) : (
                <div className="text-center text-gray-500 dark:text-textSecondary py-8">
                  暂无异常行为数据
                </div>
              )}
            </Card>
          </motion.div>

          {/* 物品使用统计图表 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.11 }}
          >
            <ObjectStatsChart
              childId={selectedChild?.id || 0}
              date={new Date().toISOString().split('T')[0]}
            />
          </motion.div>

          {/* 行为饼图 + 综合雷达图 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.12 }}
          >
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* 行为分布饼图 */}
              <Card title="🔍 行为分布" className="shadow-sm dark:bg-surface dark:border-border">
                {behaviorAnalysis && behaviorAnalysis.top_behaviors && behaviorAnalysis.top_behaviors.length > 0 ? (
                  <BehaviorPieChart
                    data={behaviorAnalysis.top_behaviors.map((b: any) => ({
                      name: b.type,
                      value: b.count,
                    }))}
                  />
                ) : (
                  <div className="text-center text-gray-500 dark:text-textSecondary py-8">
                    暂无行为数据
                  </div>
                )}
              </Card>

              {/* 综合能力雷达图 */}
              <Card title="🎯 综合能力评估" className="shadow-sm dark:bg-surface dark:border-border">
                <RadarChart
                  focusScore={summary?.avg_focus_score ?? 0}
                  studyHours={summary ? summary.total_duration / 3600 : 0}
                  postureScore={behaviorAnalysis ? Math.max(0, 100 - (behaviorAnalysis.total_count || 0) * 2) : 80}
                  efficiencyScore={summary?.efficiency_score ?? 60}
                  healthScore={summary?.health_score ?? 60}
                />
              </Card>
            </div>
          </motion.div>

          {/* 学习成就 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.15 }}
          >
            <Card title="🏆 学习成就" className="shadow-sm dark:bg-surface dark:border-border">
              {achievements && achievements.achievements.length > 0 ? (
                <div className="space-y-4">
                  <ResponsiveGrid>
                    <motion.div 
                      className="bg-yellow-50 dark:bg-yellow-900/20 rounded-lg p-4"
                      whileHover={{ scale: 1.02 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="text-gray-600 dark:text-textSecondary mb-2">总积分</div>
                      <div className="text-3xl font-bold text-yellow-600 dark:text-yellow-400">
                        {achievements.total_points}
                      </div>
                      <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                        累计获得
                      </div>
                    </motion.div>

                    <motion.div 
                      className="bg-green-50 dark:bg-green-900/20 rounded-lg p-4"
                      whileHover={{ scale: 1.02 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="text-gray-600 dark:text-textSecondary mb-2">已解锁</div>
                      <div className="text-3xl font-bold text-green-600 dark:text-green-400">
                        {achievements.unlocked_count}
                      </div>
                      <div className="text-sm text-gray-500 dark:text-textSecondary mt-2">
                        / {achievements.total_count} 个成就
                      </div>
                    </motion.div>

                    <motion.div 
                      className="bg-purple-50 dark:bg-purple-900/20 rounded-lg p-4"
                      whileHover={{ scale: 1.02 }}
                      transition={{ duration: 0.15 }}
                    >
                      <div className="text-gray-600 dark:text-textSecondary mb-2">完成度</div>
                      <Progress
                        type="circle"
                        percent={Math.round((achievements.unlocked_count / achievements.total_count) * 100)}
                        size={80}
                        strokeColor="#722ed1"
                      />
                    </motion.div>
                  </ResponsiveGrid>

                  {/* 成就列表 */}
                  <motion.div 
                    className="mt-6"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.4 }}
                  >
                    <h4 className="text-lg font-semibold mb-3 dark:text-text">成就列表</h4>
                    <CustomGrid cols={{ mobile: 1, tablet: 2, desktop: 2, wide: 2 }}>
                      {achievements.achievements.map((achievement: any) => (
                        <motion.div
                          key={achievement.id}
                          className={`p-4 rounded-lg border-2 ${
                            achievement.unlocked
                              ? 'bg-green-50 dark:bg-green-900/20 border-green-300 dark:border-green-700'
                              : 'bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700'
                          }`}
                          whileHover={{ scale: 1.02 }}
                          transition={{ duration: 0.15 }}
                        >
                          <div className="flex items-start justify-between">
                            <div className="flex items-start space-x-3">
                              <span className="text-3xl">{achievement.icon}</span>
                              <div>
                                <div className="font-semibold dark:text-text">{achievement.name}</div>
                                <div className="text-sm text-gray-600 dark:text-textSecondary">{achievement.description}</div>
                                <div className="text-xs text-gray-500 dark:text-textSecondary mt-1">
                                  {achievement.category} · {achievement.points}积分
                                </div>
                              </div>
                            </div>
                            {achievement.unlocked ? (
                              <Tag color="success">已解锁</Tag>
                            ) : (
                              <div className="text-right">
                                <div className="text-xs text-gray-500 dark:text-textSecondary mb-1">进度</div>
                                <Progress
                                  type="circle"
                                  percent={achievement.progress}
                                  size={40}
                                  strokeWidth={8}
                                />
                              </div>
                            )}
                          </div>
                        </motion.div>
                      ))}
                    </CustomGrid>
                  </motion.div>
                </div>
              ) : (
                <div className="text-center text-gray-500 dark:text-textSecondary py-8">
                  暂无成就数据
                </div>
              )}
            </Card>
          </motion.div>

          {/* AI 智能建议 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: 0.2 }}
          >
            <Card title="💡 AI 智能建议" className="shadow-sm dark:bg-surface dark:border-border">
              {suggestions && suggestions.length > 0 ? (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.4, delay: 0.5 }}
                >
                  <List
                    dataSource={suggestions}
                    renderItem={(suggestion: any) => {
                      const priorityColors = {
                        high: 'red',
                        medium: 'orange',
                        low: 'blue'
                      };
                      const priorityLabels = {
                        high: '高优先级',
                        medium: '中优先级',
                        low: '低优先级'
                      };
                      const categoryIcons = {
                        focus: '🎯',
                        health: '💪',
                        study: '📚',
                        behavior: '⚠️'
                      };

                      return (
                        <List.Item className="dark:border-border">
                          <motion.div 
                            className="w-full"
                            whileHover={{ scale: 1.01 }}
                            transition={{ duration: 0.15 }}
                          >
                            <div className="flex items-start justify-between mb-2">
                              <div className="flex items-center space-x-2">
                                <span className="text-2xl">{categoryIcons[suggestion.category as keyof typeof categoryIcons] || '💡'}</span>
                                <span className="font-semibold text-lg dark:text-text">{suggestion.title}</span>
                              </div>
                              <Tag color={priorityColors[suggestion.priority as keyof typeof priorityColors]}>
                                {priorityLabels[suggestion.priority as keyof typeof priorityLabels]}
                              </Tag>
                            </div>
                            <div className="text-gray-600 dark:text-textSecondary mb-2">{suggestion.description}</div>
                            <div className="bg-blue-50 dark:bg-blue-900/20 rounded p-3 mt-2">
                              <div className="text-sm font-medium text-blue-800 dark:text-blue-400 mb-1">💡 建议行动：</div>
                              <div className="text-sm text-blue-700 dark:text-blue-300">{suggestion.action}</div>
                            </div>
                          </motion.div>
                        </List.Item>
                      );
                    }}
                  />
                </motion.div>
              ) : (
                <motion.div 
                  className="text-center text-gray-500 dark:text-textSecondary py-8"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.3 }}
                >
                  <BulbOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
                  <div className="mt-4">暂无建议</div>
                  <div className="text-sm mt-2">学习数据积累后会生成智能建议</div>
                </motion.div>
              )}
            </Card>
          </motion.div>
        </div>
      ) : null}
    </div>
  );
};

export default Analysis;
