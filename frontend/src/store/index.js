// Redux Store 配置
import { configureStore } from '@reduxjs/toolkit'
import { persistStore, persistReducer } from 'redux-persist'
import { combineReducers } from '@reduxjs/toolkit'
import storage from 'redux-persist/lib/storage'

// 导入 reducers
import authSlice from './authSlice'
import authSliceV2 from './authSliceV2New' // 使用新的V2认证
import dataSlice from './dataSlice'
import physicalTestSlice from './physicalTestSlice'
import sportsMeetSlice from './sportsMeetSlice'
import statisticsSlice from './statisticsSlice'

// 创建安全的存储适配器
const createSafeStorage = () => {
  const isClient = typeof window !== 'undefined'
  
  if (!isClient) {
    // 服务端渲染时的空存储
    return {
      getItem: () => Promise.resolve(null),
      setItem: () => Promise.resolve(),
      removeItem: () => Promise.resolve(),
    }
  }
  
  // 客户端存储，添加错误处理
  return {
    getItem: (key) => {
      try {
        return Promise.resolve(localStorage.getItem(key))
      } catch (error) {
        console.warn('localStorage.getItem error:', error)
        return Promise.resolve(null)
      }
    },
    setItem: (key, value) => {
      try {
        localStorage.setItem(key, value)
        return Promise.resolve()
      } catch (error) {
        console.warn('localStorage.setItem error:', error)
        return Promise.resolve()
      }
    },
    removeItem: (key) => {
      try {
        localStorage.removeItem(key)
        return Promise.resolve()
      } catch (error) {
        console.warn('localStorage.removeItem error:', error)
        return Promise.resolve()
      }
    },
  }
}

// 持久化配置
const persistConfig = {
  key: 'root',
  storage: createSafeStorage(),
  whitelist: ['auth', 'authV2'], // 持久化V1和V2认证状态
}

// 合并 reducers
const rootReducer = combineReducers({
  auth: authSlice,
  authV2: authSliceV2, // 新增V2认证状态
  data: dataSlice,
  physicalTest: physicalTestSlice,
  sportsMeet: sportsMeetSlice,
  statistics: statisticsSlice
})

// 创建持久化 reducer
const persistedReducer = persistReducer(persistConfig, rootReducer)

// 配置 store
const store = configureStore({
  reducer: persistedReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: [
          'persist/PERSIST', 
          'persist/REHYDRATE',
          'persist/REGISTER',
          'persist/PURGE',
          'persist/FLUSH',
          'persist/PAUSE'
        ]
      }
    }),
  devTools: process.env.NODE_ENV !== 'production'
})

// 创建持久化器
export const persistor = persistStore(store)

export default store