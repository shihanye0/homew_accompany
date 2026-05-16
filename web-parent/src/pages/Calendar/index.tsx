import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { Card, Calendar, Empty, Spin, App, Progress, Tag, Button, Modal, InputNumber } from 'antd';
import type { Dayjs } from 'dayjs';
import dayjs from 'dayjs';
import { SettingOutlined, EditOutlined } from '@ant-design/icons';
import { useChildrenStore } from '../../store/childrenStore';
import { formatDuration } from '../../utils/format';
import { getChildCalendar } from '../../api/children';
import { getMonthlyGoal, setMonthlyGoal } from '../../api/settings';
import type { MonthlyGoal } from '../../api/settings';

interface DayData {
  date: string;
  total_duration: number;
  avg_focus_score: number;
  session_count: number;
  has_data: boolean;
}

const CalendarPage: React.FC = () => {
  const { message: antMessage } = App.useApp();
  const getSelectedChild = useChildrenStore((state) => state.getSelectedChild);
  const selectedChild = getSelectedChild();
  const [loading, setLoading] = useState(false);
  const [selectedDate, setSelectedDate] = useState<Dayjs>(dayjs());
  const [monthData, setMonthData] = useState<Record<string, DayData>>({});
  const [monthlyGoal, setMonthlyGoalState] = useState<MonthlyGoal | null>(null);
  const [goalModalVisible, setGoalModalVisible] = useState(false);
  const [goalForm, setGoalForm] = useState({
    target_hours: 60,
    target_days: 20,
    target_focus_score: undefined as number | undefined
  });

  // 加载月度数据
  const loadMonthData = useCallback(async (date: Dayjs) => {
    if (!selectedChild) return;

    setLoading(true);
    try {
      const response = await getChildCalendar(
        selectedChild.id,
        date.year(),
        date.month() + 1 // dayjs 月份从 0 开始
      );

      // 转换为 Record 格式
      const dataMap: Record<string, DayData> = {};
      if (response.data && Array.isArray(response.data)) {
        response.data.forEach((day: DayData) => {
          dataMap[day.date] = day;
        });
      }
      setMonthData(dataMap);
    } catch (error) {
      console.error('加载月度数据失败:', error);
      antMessage.error('加载数据失败');
      // 使用空数据
      setMonthData({});
    } finally {
      setLoading(false);
    }
  }, [selectedChild]);

  // 加载月度目标
  const loadMonthlyGoal = useCallback(async () => {
    if (!selectedChild) return;

    try {
      const goal = await getMonthlyGoal(
        selectedChild.id,
        selectedDate.year(),
        selectedDate.month() + 1
      );
      setMonthlyGoalState(goal);
      setGoalForm({
        target_hours: goal.target_hours,
        target_days: goal.target_days,
        target_focus_score: goal.target_focus_score
      });
    } catch (error) {
      console.error('加载月度目标失败:', error);
    }
  }, [selectedChild, selectedDate]);

  useEffect(() => {
    loadMonthData(selectedDate);
    loadMonthlyGoal();
  }, [loadMonthData, loadMonthlyGoal]);

  // 保存月度目标
  const handleSaveGoal = async () => {
    if (!selectedChild) return;

    try {
      const updatedGoal = await setMonthlyGoal(selectedChild.id, {
        year: selectedDate.year(),
        month: selectedDate.month() + 1,
        target_hours: goalForm.target_hours,
        target_days: goalForm.target_days,
        target_focus_score: goalForm.target_focus_score
      });
      setMonthlyGoalState(updatedGoal);
      setGoalModalVisible(false);
      antMessage.success('目标设置成功');
    } catch (error) {
      console.error('保存月度目标失败:', error);
      antMessage.error('保存失败');
    }
  };

  // 日期单元格渲染
  const dateCellRender = useCallback((date: Dayjs) => {
    const dateStr = date.format('YYYY-MM-DD');
    const dayData = monthData[dateStr];

    if (!dayData) return null;

    const hours = Math.floor(dayData.total_duration / 3600);
    const minutes = Math.floor((dayData.total_duration % 3600) / 60);

    return (
      <div className="text-xs">
        <div className="font-semibold text-blue-600">
          {hours}h {minutes}m
        </div>
        <div className="text-gray-500">
          {dayData.avg_focus_score.toFixed(0)}%
        </div>
      </div>
    );
  }, [monthData]);

  // 月份改变
  const onPanelChange = useCallback((date: Dayjs) => {
    setSelectedDate(date);
    loadMonthData(date);
  }, [loadMonthData]);

  // 日期选择
  const onSelect = useCallback((date: Dayjs) => {
    setSelectedDate(date);
  }, []);

  // 当前选中日期的数据
  const selectedDateStr = useMemo(() => selectedDate.format('YYYY-MM-DD'), [selectedDate]);
  const selectedDayData = useMemo(() => monthData[selectedDateStr], [monthData, selectedDateStr]);

  // 使用月度目标或计算默认值
  const targetHours = monthlyGoal?.target_hours || 60;
  const targetDays = monthlyGoal?.target_days || 20;
  const currentHours = monthlyGoal?.current_hours || 0;
  const currentDays = monthlyGoal?.current_days || 0;
  const currentFocus = monthlyGoal?.current_focus_score || 0;
  const progressHours = monthlyGoal?.progress_hours || 0;
  const progressDays = monthlyGoal?.progress_days || 0;

  // 计算本月统计（用于徽章）
  const monthStats = useMemo(() => {
    const stats = Object.values(monthData).reduce(
      (acc, day) => ({
        totalDuration: acc.totalDuration + day.total_duration,
        totalDays: acc.totalDays + 1,
        totalSessions: acc.totalSessions + day.session_count,
      }),
      { totalDuration: 0, totalDays: 0, totalSessions: 0 }
    );

    const monthHours = Math.floor(stats.totalDuration / 3600);
    const monthMinutes = Math.floor((stats.totalDuration % 3600) / 60);
    const monthProgress = (stats.totalDuration / (targetHours * 3600)) * 100;

    return {
      ...stats,
      monthHours,
      monthMinutes,
      monthProgress,
    };
  }, [monthData, targetHours]);

  if (!selectedChild) {
    return (
      <div className="flex items-center justify-center h-full">
        <Empty description="请先选择一个孩子" />
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* 页面标题 */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">
            📅 学习日历 - {selectedChild.nickname || selectedChild.username}
          </h1>
          <p className="text-gray-500 mt-1">
            {selectedDate.format('YYYY年MM月')}
          </p>
        </div>
        <Button
          type="primary"
          icon={<SettingOutlined />}
          onClick={() => setGoalModalVisible(true)}
        >
          设置目标
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 日历主体 */}
        <div className="lg:col-span-2">
          <Card className="shadow-sm">
            {loading ? (
              <div className="flex items-center justify-center h-96">
                <Spin size="large" />
              </div>
            ) : (
              <Calendar
                value={selectedDate}
                onSelect={onSelect}
                onPanelChange={onPanelChange}
                cellRender={dateCellRender}
                fullscreen={false}
              />
            )}
          </Card>
        </div>

        {/* 右侧信息栏 */}
        <div className="space-y-6">
          {/* 今日详情 */}
          <Card title={`📝 ${selectedDate.format('MM月DD日')} 详情`} className="shadow-sm">
            {selectedDayData ? (
              <div className="space-y-4">
                <div className="bg-blue-50 rounded-lg p-4">
                  <div className="text-gray-600 text-sm mb-1">学习时长</div>
                  <div className="text-2xl font-bold text-blue-600">
                    {formatDuration(selectedDayData.total_duration)}
                  </div>
                </div>

                <div className="bg-green-50 rounded-lg p-4">
                  <div className="text-gray-600 text-sm mb-1">平均专注度</div>
                  <div className="text-2xl font-bold text-green-600">
                    {selectedDayData.avg_focus_score.toFixed(0)}%
                  </div>
                </div>

                <div className="bg-purple-50 rounded-lg p-4">
                  <div className="text-gray-600 text-sm mb-1">学习次数</div>
                  <div className="text-2xl font-bold text-purple-600">
                    {selectedDayData.session_count} 次
                  </div>
                </div>
              </div>
            ) : (
              <Empty description="当天无学习记录" />
            )}
          </Card>

          {/* 本月目标 */}
          <Card
            title="🎯 本月目标"
            className="shadow-sm"
            extra={
              <Button
                type="link"
                size="small"
                icon={<EditOutlined />}
                onClick={() => setGoalModalVisible(true)}
              >
                编辑
              </Button>
            }
          >
            <div className="space-y-4">
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-600">学习时长</span>
                  <span className="font-semibold">
                    {currentHours.toFixed(1)}h / {targetHours}h
                  </span>
                </div>
                <Progress
                  percent={Math.min(Math.round(progressHours), 100)}
                  strokeColor="#2563EB"
                  format={() => `${Math.round(progressHours)}%`}
                />
              </div>

              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-600">学习天数</span>
                  <span className="font-semibold">
                    {currentDays} 天 / {targetDays} 天
                  </span>
                </div>
                <Progress
                  percent={Math.min(Math.round(progressDays), 100)}
                  strokeColor="#10B981"
                  format={() => `${Math.round(progressDays)}%`}
                />
              </div>

              {monthlyGoal?.target_focus_score !== undefined && monthlyGoal.target_focus_score !== null && (
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-gray-600">专注度</span>
                    <span className="font-semibold">
                      {currentFocus.toFixed(0)}% / {monthlyGoal.target_focus_score}%
                    </span>
                  </div>
                  <Progress
                    percent={Math.min(Math.round((currentFocus / monthlyGoal.target_focus_score!) * 100), 100)}
                    strokeColor="#9333EA"
                    format={() => `${Math.round((currentFocus / monthlyGoal.target_focus_score!) * 100)}%`}
                  />
                </div>
              )}

              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-600">学习次数</span>
                  <span className="font-semibold">
                    {monthStats.totalSessions} 次
                  </span>
                </div>
              </div>
            </div>
          </Card>

          {/* 实时进度徽章 */}
          <Card
            title="📊 实时进度"
            className="shadow-sm"
            extra={
              <Button
                type="link"
                size="small"
                onClick={() => window.location.href = '/analysis'}
              >
                查看完整成就 →
              </Button>
            }
          >
            <div className="flex flex-wrap gap-2">
              {/* 本月已学习天数 */}
              <Tag color={currentDays > 0 ? 'blue' : 'default'}>
                📅 本月已学习 {currentDays} 天
              </Tag>

              {/* 本月已学习时长 */}
              <Tag color={currentHours >= 1 ? 'green' : 'default'}>
                ⏱️ 本月已学习 {currentHours.toFixed(1)} 小时
              </Tag>

              {/* 目标完成进度 */}
              <Tag color={progressHours >= 100 ? 'gold' : 'orange'}>
                🎯 目标进度 {Math.round(progressHours)}%
              </Tag>

              {/* 学习天数完成进度 */}
              <Tag color={progressDays >= 100 ? 'purple' : 'cyan'}>
                📆 天数进度 {Math.round(progressDays)}%
              </Tag>

              {/* 本月平均专注度 */}
              {monthlyGoal?.current_focus_score !== undefined && monthlyGoal.current_focus_score > 0 && (
                <Tag color="red">
                  🎯 平均专注度 {monthlyGoal.current_focus_score.toFixed(0)}%
                </Tag>
              )}

              {/* 目标已达成提示 */}
              {progressHours >= 100 && (
                <Tag color="success">✅ 本月学习时长目标已达成</Tag>
              )}
              {progressDays >= 100 && (
                <Tag color="success">✅ 本月学习天数目标已达成</Tag>
              )}
            </div>

            <div className="mt-4 text-sm text-gray-500">
              💡 点击右上角"查看完整成就"进入分析页面，可查看更多成就和积分信息
            </div>
          </Card>
        </div>
      </div>

      {/* 设置目标弹窗 */}
      <Modal
        title="设置本月目标"
        open={goalModalVisible}
        onOk={handleSaveGoal}
        onCancel={() => setGoalModalVisible(false)}
        okText="保存"
        cancelText="取消"
      >
        <div className="space-y-4 py-4">
          <div>
            <label className="block text-gray-700 mb-2">学习时长目标（小时）</label>
            <InputNumber
              min={1}
              max={300}
              value={goalForm.target_hours}
              onChange={(value) => setGoalForm({ ...goalForm, target_hours: value || 60 })}
              style={{ width: '100%' }}
              addonAfter="小时"
            />
          </div>

          <div>
            <label className="block text-gray-700 mb-2">学习天数目标（天）</label>
            <InputNumber
              min={1}
              max={31}
              value={goalForm.target_days}
              onChange={(value) => setGoalForm({ ...goalForm, target_days: value || 20 })}
              style={{ width: '100%' }}
              addonAfter="天"
            />
          </div>

          <div>
            <label className="block text-gray-700 mb-2">目标专注分数（选填）</label>
            <InputNumber
              min={0}
              max={100}
              value={goalForm.target_focus_score}
              onChange={(value) => setGoalForm({ ...goalForm, target_focus_score: value ?? undefined })}
              style={{ width: '100%' }}
              addonAfter="%"
              placeholder="不设置则不显示"
            />
          </div>

          <div className="text-gray-500 text-sm bg-gray-50 p-3 rounded">
            {selectedDate.format('YYYY年MM月')} 目标设置后，当前进度将自动计算显示。
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default CalendarPage;
