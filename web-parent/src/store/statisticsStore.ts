import { create } from 'zustand';
import { getTodaySummary, getWeekSummary, getCalendarData } from '../api/statistics';
import type { TodaySummary, WeekSummary, CalendarData } from '../utils/format';

// Cache timeout: 5 minutes
const CACHE_TIMEOUT = 5 * 60 * 1000;

interface CacheEntry<T> {
  data: T;
  timestamp: number;
}

interface StatisticsState {
  // Cache storage
  todayCache: Map<number, CacheEntry<TodaySummary>>;
  weekCache: Map<number, CacheEntry<WeekSummary>>;
  calendarCache: Map<string, CacheEntry<CalendarData>>;
  
  // Loading states
  loadingToday: Set<number>;
  loadingWeek: Set<number>;
  loadingCalendar: Set<string>;
  
  // Actions
  getTodaySummary: (childId: number) => Promise<TodaySummary>;
  getWeekSummary: (childId: number) => Promise<WeekSummary>;
  getCalendarData: (childId: number, year: number, month: number) => Promise<CalendarData>;
  invalidateCache: (childId?: number) => void;
  updateFromWebSocket: (childId: number, data: Partial<TodaySummary>) => void;
}

/**
 * 检查缓存是否过期
 */
function isCacheValid<T>(entry: CacheEntry<T> | undefined): boolean {
  if (!entry) return false;
  return Date.now() - entry.timestamp < CACHE_TIMEOUT;
}

/**
 * 生成日历缓存键
 */
function getCalendarKey(childId: number, year: number, month: number): string {
  return `${childId}-${year}-${month}`;
}

export const useStatisticsStore = create<StatisticsState>((set, get) => ({
  todayCache: new Map(),
  weekCache: new Map(),
  calendarCache: new Map(),
  loadingToday: new Set(),
  loadingWeek: new Set(),
  loadingCalendar: new Set(),

  /**
   * 获取今日总结（带缓存）
   */
  getTodaySummary: async (childId: number) => {
    const state = get();
    
    // Check cache first
    const cached = state.todayCache.get(childId);
    if (isCacheValid(cached)) {
      console.log(`[统计缓存] 使用今日总结缓存 (childId: ${childId})`);
      return cached!.data;
    }
    
    // Check if already loading
    if (state.loadingToday.has(childId)) {
      console.log(`[统计缓存] 今日总结正在加载中 (childId: ${childId})`);
      // Wait for existing request
      await new Promise(resolve => setTimeout(resolve, 100));
      return get().getTodaySummary(childId);
    }
    
    // Mark as loading
    set(state => ({
      loadingToday: new Set(state.loadingToday).add(childId)
    }));
    
    try {
      console.log(`[统计缓存] 从API获取今日总结 (childId: ${childId})`);
      const data = await getTodaySummary(childId);
      
      // Update cache
      set(state => {
        const newCache = new Map(state.todayCache);
        newCache.set(childId, {
          data,
          timestamp: Date.now()
        });
        
        const newLoading = new Set(state.loadingToday);
        newLoading.delete(childId);
        
        return {
          todayCache: newCache,
          loadingToday: newLoading
        };
      });
      
      return data;
    } catch (error) {
      // Remove loading state on error
      set(state => {
        const newLoading = new Set(state.loadingToday);
        newLoading.delete(childId);
        return { loadingToday: newLoading };
      });
      throw error;
    }
  },

  /**
   * 获取本周总结（带缓存）
   */
  getWeekSummary: async (childId: number) => {
    const state = get();
    
    // Check cache first
    const cached = state.weekCache.get(childId);
    if (isCacheValid(cached)) {
      console.log(`[统计缓存] 使用本周总结缓存 (childId: ${childId})`);
      return cached!.data;
    }
    
    // Check if already loading
    if (state.loadingWeek.has(childId)) {
      console.log(`[统计缓存] 本周总结正在加载中 (childId: ${childId})`);
      // Wait for existing request
      await new Promise(resolve => setTimeout(resolve, 100));
      return get().getWeekSummary(childId);
    }
    
    // Mark as loading
    set(state => ({
      loadingWeek: new Set(state.loadingWeek).add(childId)
    }));
    
    try {
      console.log(`[统计缓存] 从API获取本周总结 (childId: ${childId})`);
      const data = await getWeekSummary(childId);
      
      // Update cache
      set(state => {
        const newCache = new Map(state.weekCache);
        newCache.set(childId, {
          data,
          timestamp: Date.now()
        });
        
        const newLoading = new Set(state.loadingWeek);
        newLoading.delete(childId);
        
        return {
          weekCache: newCache,
          loadingWeek: newLoading
        };
      });
      
      return data;
    } catch (error) {
      // Remove loading state on error
      set(state => {
        const newLoading = new Set(state.loadingWeek);
        newLoading.delete(childId);
        return { loadingWeek: newLoading };
      });
      throw error;
    }
  },

  /**
   * 获取日历数据（带缓存）
   */
  getCalendarData: async (childId: number, year: number, month: number) => {
    const state = get();
    const cacheKey = getCalendarKey(childId, year, month);
    
    // Check cache first
    const cached = state.calendarCache.get(cacheKey);
    if (isCacheValid(cached)) {
      console.log(`[统计缓存] 使用日历数据缓存 (key: ${cacheKey})`);
      return cached!.data;
    }
    
    // Check if already loading
    if (state.loadingCalendar.has(cacheKey)) {
      console.log(`[统计缓存] 日历数据正在加载中 (key: ${cacheKey})`);
      // Wait for existing request
      await new Promise(resolve => setTimeout(resolve, 100));
      return get().getCalendarData(childId, year, month);
    }
    
    // Mark as loading
    set(state => ({
      loadingCalendar: new Set(state.loadingCalendar).add(cacheKey)
    }));
    
    try {
      console.log(`[统计缓存] 从API获取日历数据 (key: ${cacheKey})`);
      const data = await getCalendarData(childId, year, month);
      
      // Update cache
      set(state => {
        const newCache = new Map(state.calendarCache);
        newCache.set(cacheKey, {
          data,
          timestamp: Date.now()
        });
        
        const newLoading = new Set(state.loadingCalendar);
        newLoading.delete(cacheKey);
        
        return {
          calendarCache: newCache,
          loadingCalendar: newLoading
        };
      });
      
      return data;
    } catch (error) {
      // Remove loading state on error
      set(state => {
        const newLoading = new Set(state.loadingCalendar);
        newLoading.delete(cacheKey);
        return { loadingCalendar: newLoading };
      });
      throw error;
    }
  },

  /**
   * 清除缓存
   * @param childId 如果提供，只清除该孩子的缓存；否则清除所有缓存
   */
  invalidateCache: (childId?: number) => {
    if (childId !== undefined) {
      console.log(`[统计缓存] 清除孩子 ${childId} 的缓存`);
      set(state => {
        const newTodayCache = new Map(state.todayCache);
        const newWeekCache = new Map(state.weekCache);
        const newCalendarCache = new Map(state.calendarCache);
        
        newTodayCache.delete(childId);
        newWeekCache.delete(childId);
        
        // Remove all calendar entries for this child
        for (const key of newCalendarCache.keys()) {
          if (key.startsWith(`${childId}-`)) {
            newCalendarCache.delete(key);
          }
        }
        
        return {
          todayCache: newTodayCache,
          weekCache: newWeekCache,
          calendarCache: newCalendarCache
        };
      });
    } else {
      console.log('[统计缓存] 清除所有缓存');
      set({
        todayCache: new Map(),
        weekCache: new Map(),
        calendarCache: new Map()
      });
    }
  },

  /**
   * 从WebSocket更新数据
   * @param childId 孩子ID
   * @param data 部分更新数据
   */
  updateFromWebSocket: (childId: number, data: Partial<TodaySummary>) => {
    console.log(`[统计缓存] WebSocket更新 (childId: ${childId})`, data);
    
    set(state => {
      const cached = state.todayCache.get(childId);
      if (!cached) {
        // No cache to update
        return state;
      }
      
      const newCache = new Map(state.todayCache);
      newCache.set(childId, {
        data: {
          ...cached.data,
          ...data
        },
        timestamp: Date.now() // Refresh timestamp
      });
      
      return { todayCache: newCache };
    });
  }
}));
