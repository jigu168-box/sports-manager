import { configureStore } from '@reduxjs/toolkit'

// 状态管理 - 使用统一的文件名
import authSlice from './authSlice'
import dataSlice from './dataSlice'
import physicalTestSlice from './physicalTestSlice'
import sportsMeetSlice from './sportsMeetSlice'
import adminSlice from './adminSlice'

// 配置 Store
export const store = configureStore({
  reducer: {
    auth: authSlice,
    data: dataSlice,
    physicalTest: physicalTestSlice,
    sportsMeet: sportsMeetSlice,
    admin: adminSlice,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
      },
    }),
  devTools: process.env.NODE_ENV !== 'production',
})

export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch

export default store