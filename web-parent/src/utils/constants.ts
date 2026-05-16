// 常量定义

export const ALERT_TYPES = {
  HEAD_DOWN: '低头',
  LAYING: '趴桌',
  LOOKING_AROUND: '东张西望',
  LOOKING_AWAY: '看向别处',
  TOUCHING_FACE: '摸脸',
  PHONE_USAGE: '使用手机',
  LEAVING_SEAT: '离开座位',
} as const;

export const ALERT_SEVERITY = {
  low: '轻微',
  medium: '中等',
  high: '严重',
} as const;

export const POSTURE_STATUS = {
  NORMAL: '正常坐姿',
  HEAD_DOWN: '低头',
  LAYING: '趴桌',
  STANDING: '站立',
  AWAY: '离开',
} as const;

export const FOCUS_LEVELS = {
  EXCELLENT: { min: 90, label: '优秀', color: '#52c41a' },
  GOOD: { min: 75, label: '良好', color: '#1890ff' },
  FAIR: { min: 60, label: '一般', color: '#faad14' },
  POOR: { min: 0, label: '较差', color: '#f5222d' },
} as const;

export const DATE_RANGES = {
  TODAY: 'today',
  YESTERDAY: 'yesterday',
  LAST_7_DAYS: 'last_7_days',
  LAST_30_DAYS: 'last_30_days',
  THIS_WEEK: 'this_week',
  THIS_MONTH: 'this_month',
} as const;
