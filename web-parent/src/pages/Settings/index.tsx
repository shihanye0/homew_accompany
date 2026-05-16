import React, { useState, useEffect } from 'react';
import { Card, Form, Button, Switch, InputNumber, App, Divider, List, Tag, Modal, Spin, Select } from 'antd';
import { SaveOutlined, DeleteOutlined, ExclamationCircleOutlined, ReloadOutlined } from '@ant-design/icons';
import { useAuthStore } from '../../store/authStore';
import { useChildrenStore } from '../../store/childrenStore';
import { unbindChild } from '../../api/children';
import { getSettings, updateSettings, resetSettings, type UserSettings } from '../../api/settings';

const { confirm } = Modal;
const { Option } = Select;

const Settings: React.FC = () => {
  const { message } = App.useApp();
  const { user } = useAuthStore();
  const { children, loadChildren } = useChildrenStore();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [loadingSettings, setLoadingSettings] = useState(true);
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const [_settings, setSettings] = useState<UserSettings | null>(null);

  useEffect(() => {
    loadChildren();
    loadSettingsData();
  }, []);

  const loadSettingsData = async () => {
    setLoadingSettings(true);
    try {
      const data = await getSettings();
      setSettings(data);
      form.setFieldsValue({
        alert_threshold: data.alert_threshold,
        focus_threshold: data.focus_threshold,
        enable_sound: data.enable_sound,
        enable_desktop_notification: data.enable_desktop_notification,
        enable_email: data.enable_email,
        study_duration_reminder: data.study_duration_reminder,
        break_reminder: data.break_reminder,
        posture_reminder: data.posture_reminder,
        theme: data.theme,
        language: data.language,
        timezone: data.timezone,
      });
    } catch (error: any) {
      message.error(error.response?.data?.detail || '加载设置失败');
    } finally {
      setLoadingSettings(false);
    }
  };

  const handleSave = async (values: any) => {
    setLoading(true);
    try {
      const data = await updateSettings(values);
      setSettings(data);
      message.success('设置保存成功！');
    } catch (error: any) {
      message.error(error.response?.data?.detail || '保存设置失败');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    confirm({
      title: '确认重置',
      icon: <ExclamationCircleOutlined />,
      content: '确定要将所有设置重置为默认值吗？',
      okText: '确认重置',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          const data = await resetSettings();
          setSettings(data);
          form.setFieldsValue({
            alert_threshold: data.alert_threshold,
            focus_threshold: data.focus_threshold,
            enable_sound: data.enable_sound,
            enable_desktop_notification: data.enable_desktop_notification,
            enable_email: data.enable_email,
            study_duration_reminder: data.study_duration_reminder,
            break_reminder: data.break_reminder,
            posture_reminder: data.posture_reminder,
            theme: data.theme,
            language: data.language,
            timezone: data.timezone,
          });
          message.success('设置已重置为默认值！');
        } catch (error: any) {
          message.error(error.response?.data?.detail || '重置设置失败');
        }
      },
    });
  };

  const handleUnbind = (childId: number, childName: string) => {
    confirm({
      title: '确认解绑',
      icon: <ExclamationCircleOutlined />,
      content: `确定要解绑孩子 "${childName}" 吗？解绑后将无法查看该孩子的学习数据。`,
      okText: '确认解绑',
      okType: 'danger',
      cancelText: '取消',
      onOk: async () => {
        try {
          await unbindChild(childId);
          message.success('解绑成功！');
          loadChildren();
        } catch (error: any) {
          message.error(error.response?.data?.detail || '解绑失败');
        }
      },
    });
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">⚙️ 设置</h1>
          <p className="text-gray-500 mt-1">管理您的账号和通知偏好</p>
        </div>
        <Button
          icon={<ReloadOutlined />}
          onClick={handleReset}
          disabled={loadingSettings}
        >
          重置为默认值
        </Button>
      </div>

      {loadingSettings ? (
        <div className="flex justify-center items-center py-20">
          <Spin size="large" tip="加载设置中..." />
        </div>
      ) : (
        <>
          {/* 账号信息 */}
          <Card title="👤 账号信息" className="shadow-sm">
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-gray-600">用户名：</span>
                <span className="font-medium">{user?.username}</span>
              </div>
              <Divider className="my-3" />
              <div className="flex justify-between items-center">
                <span className="text-gray-600">昵称：</span>
                <span className="font-medium">{user?.nickname || '未设置'}</span>
              </div>
              <Divider className="my-3" />
              <div className="flex justify-between items-center">
                <span className="text-gray-600">邮箱：</span>
                <span className="font-medium">{user?.email || '未设置'}</span>
              </div>
              <Divider className="my-3" />
              <div className="flex justify-between items-center">
                <span className="text-gray-600">角色：</span>
                <Tag color="blue">家长</Tag>
              </div>
            </div>
          </Card>

          {/* 绑定的孩子 */}
          <Card title="👨‍👩‍👧‍👦 绑定的孩子" className="shadow-sm">
            {children.length === 0 ? (
              <div className="text-center text-gray-500 py-8">
                暂无绑定的孩子
              </div>
            ) : (
              <List
                dataSource={children}
                renderItem={(child) => (
                  <List.Item
                    actions={[
                      <Button
                        type="text"
                        danger
                        icon={<DeleteOutlined />}
                        onClick={() => handleUnbind(child.id, child.username)}
                      >
                        解绑
                      </Button>,
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <div className="flex items-center gap-2">
                          <span>{child.username}</span>
                          {child.is_online && <Tag color="green">在线</Tag>}
                        </div>
                      }
                      description={`昵称: ${child.nickname || '未设置'}`}
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>

          {/* 通知设置 */}
          <Card title="🔔 通知设置" className="shadow-sm">
            <Form
              form={form}
              layout="vertical"
              onFinish={handleSave}
            >
              <Form.Item
                label="异常行为提醒阈值"
                name="alert_threshold"
                help="当孩子在一个学习时段内出现异常行为次数超过此值时，将发送提醒"
                rules={[{ required: true, message: '请输入异常行为提醒阈值' }]}
              >
                <InputNumber
                  min={1}
                  max={20}
                  addonAfter="次"
                  style={{ width: '100%' }}
                />
              </Form.Item>

              <Form.Item
                label="专注度警告阈值"
                name="focus_threshold"
                help="当孩子的平均专注度低于此值时，将发送提醒"
                rules={[{ required: true, message: '请输入专注度警告阈值' }]}
              >
                <InputNumber
                  min={0}
                  max={100}
                  addonAfter="%"
                  style={{ width: '100%' }}
                />
              </Form.Item>

              <Divider />

              <Form.Item
                label="声音提醒"
                name="enable_sound"
                valuePropName="checked"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="桌面通知"
                name="enable_desktop_notification"
                valuePropName="checked"
                help="需要浏览器授权通知权限"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="邮件通知"
                name="enable_email"
                valuePropName="checked"
                help="将重要提醒发送到您的邮箱（需要先设置邮箱）"
              >
                <Switch />
              </Form.Item>

              <Divider />

              <h3 className="text-lg font-medium mb-4">⏰ 提醒设置</h3>

              <Form.Item
                label="学习时长提醒"
                name="study_duration_reminder"
                help="连续学习超过此时长后提醒休息"
                rules={[{ required: true, message: '请输入学习时长提醒' }]}
              >
                <InputNumber
                  min={5}
                  max={120}
                  addonAfter="分钟"
                  style={{ width: '100%' }}
                />
              </Form.Item>

              <Form.Item
                label="休息提醒间隔"
                name="break_reminder"
                help="每隔此时长提醒孩子休息一下"
                rules={[{ required: true, message: '请输入休息提醒间隔' }]}
              >
                <InputNumber
                  min={5}
                  max={60}
                  addonAfter="分钟"
                  style={{ width: '100%' }}
                />
              </Form.Item>

              <Form.Item
                label="姿势提醒"
                name="posture_reminder"
                valuePropName="checked"
                help="检测到不良姿势时提醒孩子"
              >
                <Switch />
              </Form.Item>

              <Divider />

              <h3 className="text-lg font-medium mb-4">🎨 显示偏好</h3>

              <Form.Item
                label="主题"
                name="theme"
                rules={[{ required: true, message: '请选择主题' }]}
              >
                <Select style={{ width: '100%' }}>
                  <Option value="light">亮色主题</Option>
                  <Option value="dark">暗色主题</Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="语言"
                name="language"
                rules={[{ required: true, message: '请选择语言' }]}
              >
                <Select style={{ width: '100%' }}>
                  <Option value="zh-CN">简体中文</Option>
                  <Option value="en-US">English</Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="时区"
                name="timezone"
                rules={[{ required: true, message: '请选择时区' }]}
              >
                <Select style={{ width: '100%' }}>
                  <Option value="Asia/Shanghai">中国标准时间 (UTC+8)</Option>
                  <Option value="Asia/Tokyo">日本标准时间 (UTC+9)</Option>
                  <Option value="America/New_York">美国东部时间 (UTC-5)</Option>
                  <Option value="America/Los_Angeles">美国西部时间 (UTC-8)</Option>
                  <Option value="Europe/London">英国时间 (UTC+0)</Option>
                </Select>
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  icon={<SaveOutlined />}
                  loading={loading}
                  size="large"
                  block
                >
                  保存设置
                </Button>
              </Form.Item>
            </Form>
          </Card>

          {/* 关于 */}
          <Card title="ℹ️ 关于" className="shadow-sm">
            <div className="space-y-2 text-gray-600">
              <p><strong>作业陪伴系统 - 家长端</strong></p>
              <p>版本: v1.0.0</p>
              <p>一个智能的学习辅助系统，帮助家长更好地了解和陪伴孩子的学习过程。</p>
            </div>
          </Card>
        </>
      )}
    </div>
  );
};

export default Settings;
