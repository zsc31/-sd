/**
 * DOM安全操作工具类
 * 用于防止Vue.js中的DOM操作错误，特别是parentNode相关错误
 */

/**
 * 安全的DOM元素检查
 * @param {HTMLElement|null} element - 要检查的DOM元素
 * @returns {boolean} 元素是否安全可用
 */
export function isDOMElementSafe(element) {
  if (!element) return false
  
  try {
    // 检查元素是否存在于DOM树中
    if (!element.parentNode && !element.isConnected) return false
    
    // 检查元素是否被移除
    if (element.parentNode === null && element.isConnected === false) return false
    
    // 检查元素的基本属性
    if (!element.nodeType || element.nodeType !== Node.ELEMENT_NODE) return false
    
    return true
  } catch (error) {
    console.warn('DOM element safety check failed:', error)
    return false
  }
}

/**
 * 安全的DOM操作包装器
 * @param {Function} operation - 要执行的DOM操作
 * @param {HTMLElement} element - 目标DOM元素
 * @param {string} operationName - 操作名称（用于错误日志）
 * @returns {any} 操作结果或null
 */
export function safeDOMOperation(operation, element, operationName = 'DOM operation') {
  try {
    if (!isDOMElementSafe(element)) {
      console.warn(`${operationName} skipped: DOM element is not safe`, element)
      return null
    }
    
    return operation(element)
  } catch (error) {
    if (error.message.includes('parentNode') || error.message.includes('Cannot read properties of null')) {
      console.warn(`${operationName} failed due to DOM state:`, error.message)
      return null
    }
    throw error // 重新抛出非DOM相关错误
  }
}

/**
 * 等待DOM元素准备就绪
 * @param {Function} elementGetter - 获取元素的函数
 * @param {number} maxAttempts - 最大尝试次数
 * @param {number} interval - 检查间隔（毫秒）
 * @returns {Promise<HTMLElement|null>} 准备就绪的元素或null
 */
export function waitForDOMElement(elementGetter, maxAttempts = 10, interval = 50) {
  return new Promise((resolve) => {
    let attempts = 0
    
    const checkElement = () => {
      attempts++
      const element = elementGetter()
      
      if (isDOMElementSafe(element)) {
        resolve(element)
        return
      }
      
      if (attempts >= maxAttempts) {
        console.warn('DOM element wait timeout after', attempts, 'attempts')
        resolve(null)
        return
      }
      
      setTimeout(checkElement, interval)
    }
    
    checkElement()
  })
}

/**
 * 安全的图表初始化包装器
 * @param {Function} initFunction - 图表初始化函数
 * @param {Function} elementGetter - 获取容器元素的函数
 * @param {string} chartName - 图表名称
 * @returns {Promise<any>} 图表实例或null
 */
export async function safeChartInit(initFunction, elementGetter, chartName = 'Chart') {
  try {
    // 等待DOM元素准备就绪
    const element = await waitForDOMElement(elementGetter)
    
    if (!element) {
      console.warn(`${chartName} initialization skipped: container element not ready`)
      return null
    }
    
    // 再次检查元素安全性
    if (!isDOMElementSafe(element)) {
      console.warn(`${chartName} initialization skipped: container element not safe`)
      return null
    }
    
    // 执行初始化
    return await safeDOMOperation(() => initFunction(element), element, `${chartName} initialization`)
  } catch (error) {
    console.error(`${chartName} initialization failed:`, error)
    return null
  }
}

/**
 * 安全的图表销毁包装器
 * @param {any} chartInstance - 图表实例
 * @param {string} chartName - 图表名称
 */
export function safeChartDispose(chartInstance, chartName = 'Chart') {
  if (!chartInstance) return
  
  try {
    if (typeof chartInstance.dispose === 'function') {
      chartInstance.dispose()
    } else if (typeof chartInstance.destroy === 'function') {
      chartInstance.destroy()
    }
  } catch (error) {
    console.warn(`${chartName} disposal failed:`, error.message)
  }
}

/**
 * 创建安全的Vue ref观察器
 * @param {import('vue').Ref} refObject - Vue ref对象
 * @param {Function} callback - 当ref可用时的回调
 * @param {Object} options - 选项
 * @returns {Function} 清理函数
 */
export function createSafeRefWatcher(refObject, callback, options = {}) {
  const { immediate = false, maxAttempts = 20, interval = 100 } = options
  let attempts = 0
  let timeoutId = null
  let isDestroyed = false
  
  const checkRef = () => {
    if (isDestroyed) return
    
    attempts++
    const element = refObject.value
    
    if (isDOMElementSafe(element)) {
      callback(element)
      return
    }
    
    if (attempts >= maxAttempts) {
      console.warn('Safe ref watcher timeout after', attempts, 'attempts')
      return
    }
    
    timeoutId = setTimeout(checkRef, interval)
  }
  
  if (immediate) {
    checkRef()
  }
  
  // 返回清理函数
  return () => {
    isDestroyed = true
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
  }
}

/**
 * Vue组合式API的安全DOM操作hook
 * @param {import('vue').Ref} elementRef - 元素ref
 * @param {Function} operation - 要执行的操作
 * @param {Object} options - 选项
 * @returns {Object} 包含执行函数和清理函数的对象
 */
export function useSafeDOMOperation(elementRef, operation, options = {}) {
  const { autoRetry = true, maxRetries = 3, retryDelay = 100 } = options
  let retryCount = 0
  let cleanupFn = null
  
  const execute = async (...args) => {
    try {
      const element = elementRef.value
      
      if (!isDOMElementSafe(element)) {
        if (autoRetry && retryCount < maxRetries) {
          retryCount++
          setTimeout(() => execute(...args), retryDelay)
          return
        }
        console.warn('DOM operation skipped: element not safe')
        return null
      }
      
      retryCount = 0 // 重置重试计数
      return await safeDOMOperation(() => operation(element, ...args), element, 'Safe DOM operation')
    } catch (error) {
      console.error('Safe DOM operation failed:', error)
      return null
    }
  }
  
  const cleanup = () => {
    retryCount = 0
    if (cleanupFn) {
      cleanupFn()
      cleanupFn = null
    }
  }
  
  return { execute, cleanup }
}

export default {
  isDOMElementSafe,
  safeDOMOperation,
  waitForDOMElement,
  safeChartInit,
  safeChartDispose,
  createSafeRefWatcher,
  useSafeDOMOperation
}