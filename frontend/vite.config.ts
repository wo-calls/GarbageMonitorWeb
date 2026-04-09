import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'

// https://vitejs.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const proxyApiTarget = env.VITE_PROXY_API_TARGET || 'http://localhost:8080'
  const proxyAlgoTarget = env.VITE_PROXY_ALGO_TARGET || 'http://localhost:5000'
  const proxyFileTarget = env.VITE_PROXY_FILE_TARGET || 'http://localhost:5001'

  return {
    plugins: [
      vue(),
      AutoImport({
        resolvers: [ElementPlusResolver()],
      }),
      Components({
        resolvers: [ElementPlusResolver()],
        dirs: ['src/components'],
      }),
    ],
    resolve: {
      alias: {
        '@': resolve(__dirname, 'src'),
      },
    },
    server: {
      port: 3000,
      host: '0.0.0.0',
      proxy: {
        '/api': {
          target: proxyApiTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, '/api'),
        },
        '/algo': {
          target: proxyAlgoTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/algo/, '/api'),
        },
        '/file': {
          target: proxyFileTarget,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/file/, '/api'),
        },
      },
      hmr: {
        overlay: false
      },
      watch: {
        usePolling: true
      }
    },
    optimizeDeps: {
      include: ['vue', 'vue-router', 'pinia', '@vueuse/core', 'element-plus'],
    },
    build: {
      chunkSizeWarningLimit: 2000,
      rollupOptions: {
        output: {
          manualChunks: {
            'element-plus': ['element-plus'],
            'vendor': ['vue', 'vue-router', 'pinia'],
          },
        },
      },
    },
  }
})
