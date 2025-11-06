/**
 * Vue组件安全操作工具
 * 用于防止Vue组件中的DOM操作错误
 */

import { nextTick } from 'vue'
import { isDOMElementSafe, safeDOMOperation } from './domSafety'

/**
 * 安全的Vue组件更新包装器
 * @param {Function} updateFn - 更新函数
 * @param {Object} options - 选项
 * @returns {Function} 包装后的安全更新函数
 */
export function createSafeComponentUpdate(updateFn, options = {}) {
  const { 
    maxRetries = 3, 
    retryDelay = 50, 
    componentName = 'Component',
    skipOnError = true 
  } = options
  
  return async function safeUpdate(...args) {
    let retryCount = 0
    
    const attemptUpdate = async () => {
      try {
        await nextTick()
        return await updateFn.apply(this, args)
      } catch (error) {
        // 检查是否是DOM相关错误
        if (error.message && (
          error.message.includes('parentNode') ||
          error.message.includes('Cannot read properties of null') ||
          error.message.includes('Cannot read properties of undefined')
        )) {
          console.warn(`${componentName} DOM error caught:`, error.message)
          
          if (retryCount < maxRetries) {
            retryCount++
            console.log(`${componentName} retrying update (${retryCount}/${maxRetries})`)
            await new Promise(resolve => setTimeout(resolve, retryDelay))
            return attemptUpdate()
          } else if (skipOnError) {
            console.warn(`${componentName} update skipped after ${maxRetries} retries`)
            return null
          }
        }
        
        // 重新抛出非DOM相关错误
        throw error
      }
    }
    
    return attemptUpdate()
  }
}

/**
 * 安全的Vue ref操作
 * @param {import('vue').Ref} refObject - Vue ref对象
 * @param {Function} operation - 要执行的操作
 * @param {string} operationName - 操作名称
 * @returns {any} 操作结果或null
 */
export function safeRefOperation(refObject, operation, operationName = 'Ref operation') {
  try {
    const element = refObject.value
    if (!isDOMElementSafe(element)) {
      console.warn(`${operationName} skipped: ref element not safe`)
      return null
    }
    
    return safeDOMOperation(() => operation(element), element, operationName)
  } catch (error) {
    console.error(`${operationName} failed:`, error)
    return null
  }
}

/**
 * 创建安全的Vue生命周期钩子
 * @param {Function} hookFn - 生命周期钩子函数
 * @param {string} hookName - 钩子名称
 * @returns {Function} 安全的钩子函数
 */
export function createSafeLifecycleHook(hookFn, hookName = 'Lifecycle hook') {
  return async function safeHook(...args) {
    try {
      await nextTick()
      return await hookFn.apply(this, args)
    } catch (error) {
      if (error.message && error.message.includes('parentNode')) {
        console.warn(`${hookName} DOM error handled safely:`, error.message)
        return null
      }
      throw error
    }
  }
}

/**
 * 安全的条件渲染数据更新
 * @param {Object} component - Vue组件实例
 * @param {Object} newData - 新数据
 * @param {Array} keys - 要更新的数据键
 */
export async function safeDataUpdate(component, newData, keys = []) {
  try {
    await nextTick()
    
    // 如果指定了keys，只更新这些键
    if (keys.length > 0) {
      keys.forEach(key => {
        if (newData.hasOwnProperty(key)) {
          component[key] = newData[key]
        }
      })
    } else {
      // 更新所有数据
      Object.assign(component, newData)
    }
    
    await nextTick()
  } catch (error) {
    if (error.message && error.message.includes('parentNode')) {
      console.warn('Safe data update DOM error handled:', error.message)
    } else {
      throw error
    }
  }
}

/**
 * 创建安全的Vue watch回调
 * @param {Function} watchCallback - watch回调函数
 * @param {string} watchName - watch名称
 * @returns {Function} 安全的watch回调
 */
export function createSafeWatchCallback(watchCallback, watchName = 'Watch callback') {
  return async function safeWatch(newVal, oldVal) {
    try {
      await nextTick()
      return await watchCallback.call(this, newVal, oldVal)
    } catch (error) {
      if (error.message && error.message.includes('parentNode')) {
        console.warn(`${watchName} DOM error handled safely:`, error.message)
        return null
      }
      throw error
    }
  }
}

/**
 * 安全的Vue事件处理器
 * @param {Function} eventHandler - 事件处理函数
 * @param {string} eventName - 事件名称
 * @returns {Function} 安全的事件处理器
 */
export function createSafeEventHandler(eventHandler, eventName = 'Event handler') {
  return async function safeHandler(event, ...args) {
    try {
      // 检查事件目标是否安全
      if (event && event.target && !isDOMElementSafe(event.target)) {
        console.warn(`${eventName} skipped: event target not safe`)
        return null
      }
      
      return await eventHandler.call(this, event, ...args)
    } catch (error) {
      if (error.message && error.message.includes('parentNode')) {
        console.warn(`${eventName} DOM error handled safely:`, error.message)
        return null
      }
      throw error
    }
  }
}

/**
 * Vue组件混入，提供安全的DOM操作方法
 */
export const SafeComponentMixin = {
  methods: {
    // 安全的$nextTick包装器
    async $safeNextTick(callback) {
      try {
        await nextTick()
        if (callback) {
          return await callback()
        }
      } catch (error) {
        if (error.message && error.message.includes('parentNode')) {
          console.warn('Safe nextTick DOM error handled:', error.message)
          return null
        }
        throw error
      }
    },
    
    // 安全的ref操作
    $safeRefOp(refName, operation, operationName) {
      const ref = this.$refs[refName]
      if (!ref) {
        console.warn(`Ref ${refName} not found`)
        return null
      }
      
      return safeRefOperation({ value: ref }, operation, operationName || `${refName} operation`)
    },
    
    // 安全的数据更新
    async $safeDataUpdate(newData, keys) {
      return safeDataUpdate(this, newData, keys)
    }
  }
}

export default {
  createSafeComponentUpdate,
  safeRefOperation,
  createSafeLifecycleHook,
  safeDataUpdate,
  createSafeWatchCallback,
  createSafeEventHandler,
  SafeComponentMixin
}