import { configureStore } from '@reduxjs/toolkit'

// V2状态管理 - 使用正确的文件名
import authSliceV2 from './authSliceV2New'
import dataSliceV2 from './dataSliceV2'
import physicalTestSliceV2 from './physicalTestSliceV2'
import sportsMeetSliceV2 from './sportsMeetSliceV2'
import adminSliceV2 from './adminSliceV2'

// 配置V2 Store
export const store = configureStore({
  reducer: {
    authV2: authSliceV2,
    dataV2: dataSliceV2,
    physicalTestV2: physicalTestSliceV2,
    sportsMeetV2: sportsMeetSliceV2,
    adminV2: adminSliceV2,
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