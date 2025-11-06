const { defineConfig } = require('@vue/cli-service')

module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    port: 8084,
    host: '0.0.0.0',  // 允许外部访问
    allowedHosts: [
      'localhost',
      '127.0.0.1',
      '0.0.0.0',
      '172.16.112.138',
      '1116zzfn62934.vicp.fun',
      '.vicp.fun'  // 允许所有vicp.fun子域名
    ],
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, PATCH, OPTIONS',
      'Access-Control-Allow-Headers': 'X-Requested-With, content-type, Authorization'
    },
    client: {
      webSocketURL: 'auto://0.0.0.0:0/ws',  // 支持外部访问的WebSocket
      overlay: {
        errors: true,
        warnings: false,
        runtimeErrors: (error) => {
          // 过滤 ResizeObserver 错误
          if (error.message && error.message.includes('ResizeObserver loop completed with undelivered notifications')) {
            return false;
          }
          return true;
        }
      }
    },
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        logLevel: 'debug'
      },
      '/mobile-verify': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        logLevel: 'debug'
      }
    }
  },
  publicPath: process.env.NODE_ENV === 'production' ? '/static/' : '/',
  outputDir: '../static/dist',
  assetsDir: 'assets',
  
  // 优化构建性能
  configureWebpack: {
    optimization: {
      splitChunks: {
        chunks: 'all',
        cacheGroups: {
          vendor: {
            name: 'chunk-vendors',
            test: /[\\/]node_modules[\\/]/,
            priority: 10,
            chunks: 'initial'
          },
          elementPlus: {
            name: 'chunk-elementPlus',
            priority: 20,
            test: /[\\/]node_modules[\\/]_?element-plus(.*)/
          }
        }
      }
    }
  },
  
  // 开发环境优化
  chainWebpack: config => {
    if (process.env.NODE_ENV === 'development') {
      config.optimization.splitChunks({
        chunks: 'all'
      })
    }
  }
})