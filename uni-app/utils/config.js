const ENV = {
  dev: {
    baseUrl: 'http://localhost:8080',
    apiPrefix: '/api',
    refreshInterval: 30000,
    requestTimeout: 15000,
  },
  prod: {
    baseUrl: 'https://your-domain.com',
    apiPrefix: '/api',
    refreshInterval: 30000,
    requestTimeout: 15000,
  },
}

const currentEnv = 'dev'

export default {
  ...ENV[currentEnv],
  currentEnv,
  isDev: currentEnv === 'dev',
}
