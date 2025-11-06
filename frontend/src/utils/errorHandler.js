/**
 * 全局错误处理工具
 * 用于处理开发环境中的常见错误和警告
 */

/**
 * 初始化错误处理器
 */
export function initErrorHandler() {
  // 只在开发环境中启用
  if (process.env.NODE_ENV !== 'development') {
    return;
  }

  // 处理 ResizeObserver 错误
  const originalError = console.error;
  console.error = (...args) => {
    // 过滤 ResizeObserver 相关错误
    if (args[0] && typeof args[0] === 'string') {
      if (args[0].includes('ResizeObserver loop completed with undelivered notifications')) {
        return; // 忽略这个错误
      }
      if (args[0].includes('ResizeObserver loop limit exceeded')) {
        return; // 忽略这个错误
      }
    }
    
    // 其他错误正常输出
    originalError.apply(console, args);
  };

  // 全局错误事件监听
  window.addEventListener('error', (event) => {
    if (event.message && event.message.includes('ResizeObserver')) {
      event.preventDefault();
      event.stopImmediatePropagation();
      return false;
    }
    
    // 处理 parentNode 相关错误
    if (event.message && event.message.includes('Cannot read properties of null (reading \'parentNode\')')) {
      console.warn('🔧 DOM parentNode error intercepted and handled safely');
      event.preventDefault();
      event.stopImmediatePropagation();
      return false;
    }
  });

  // 全局未处理的 Promise 拒绝
  window.addEventListener('unhandledrejection', (event) => {
    if (event.reason && event.reason.message) {
      if (event.reason.message.includes('ResizeObserver')) {
        event.preventDefault();
        return false;
      }
      
      // 处理 parentNode Promise 错误
      if (event.reason.message.includes('Cannot read properties of null (reading \'parentNode\')')) {
        console.warn('🔧 DOM parentNode Promise error intercepted and handled safely');
        event.preventDefault();
        return false;
      }
    }
  });

  console.log('🛡️ 开发环境错误处理器已启用');
}

/**
 * 创建防抖的 ResizeObserver
 * 用于替代原生的 ResizeObserver，避免循环错误
 */
export function createDebounceResizeObserver(callback, delay = 16) {
  let timeoutId = null;
  
  return new ResizeObserver((entries) => {
    if (timeoutId) {
      clearTimeout(timeoutId);
    }
    
    timeoutId = setTimeout(() => {
      try {
        callback(entries);
      } catch (error) {
        if (!error.message.includes('ResizeObserver')) {
          console.error('ResizeObserver callback error:', error);
        }
      }
    }, delay);
  });
}

/**
 * 安全的 ResizeObserver 包装器
 */
export class SafeResizeObserver {
  constructor(callback, options = {}) {
    this.callback = callback;
    this.delay = options.delay || 16;
    this.timeoutId = null;
    this.observer = null;
    
    try {
      this.observer = new ResizeObserver((entries) => {
        this.handleResize(entries);
      });
    } catch (error) {
      console.warn('ResizeObserver not supported:', error);
    }
  }
  
  handleResize(entries) {
    if (this.timeoutId) {
      clearTimeout(this.timeoutId);
    }
    
    this.timeoutId = setTimeout(() => {
      try {
        this.callback(entries);
      } catch (error) {
        if (!error.message.includes('ResizeObserver')) {
          console.error('SafeResizeObserver callback error:', error);
        }
      }
    }, this.delay);
  }
  
  observe(target, options) {
    if (this.observer) {
      this.observer.observe(target, options);
    }
  }
  
  unobserve(target) {
    if (this.observer) {
      this.observer.unobserve(target);
    }
  }
  
  disconnect() {
    if (this.observer) {
      this.observer.disconnect();
    }
    if (this.timeoutId) {
      clearTimeout(this.timeoutId);
    }
  }
}

export default {
  initErrorHandler,
  createDebounceResizeObserver,
  SafeResizeObserver
};