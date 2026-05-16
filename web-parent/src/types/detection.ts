// 物品检测类型定义

export interface DetectionResult {
  id: number;
  user_id: number;
  session_id: string;
  detected_objects: string[];
  phone_duration: number;
  focus_score: number;
  timestamp: string;
}

export interface CurrentDetection {
  child_id: number;
  objects: string[];
  phone_detected: boolean;
  phone_duration: number;
  focus_score: number;
  last_update: string;
}

export const CLASS_NAMES = {
  pen: '钢笔',
  phone: '手机',
  ruler: '尺子',
  eraser: '橡皮',
  water_bottle: '水杯',
  book: '书本',
  notebook: '笔记本',
  pencil: '铅笔',
  bag: '书包',
  cup: '水杯',
} as const;

export type ClassNameKey = keyof typeof CLASS_NAMES;

// 获取物品的中文名称
export const getClassName = (key: string): string => {
  return CLASS_NAMES[key as ClassNameKey] || key;
};

// 判断是否为手机
export const isPhone = (obj: string): boolean => {
  return obj === 'phone';
};
