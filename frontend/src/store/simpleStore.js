// 简单的Redux store配置（不使用persist）
import { configureStore } from '@reduxjs/toolkit'
import { combineReducers } from '@reduxjs/toolkit'

// 导入reducers
import authSlice from './authSlice'
import authSliceV2 from './authSliceV2New'
import dataSlice from './dataSlice'
import physicalTestSlice from './physicalTestSlice'
import sportsMeetSlice from './sportsMeetSlice'
import statisticsSlice from './statisticsSlice'

// 直接合并reducers（不使用persist）
const rootReducer = combineReducers({
  auth: authSlice,
  authV2: authSliceV2,
  data: dataSlice,
  physicalTest: physicalTestSlice,
  sportsMeet: sportsMeetSlice,
  statistics: statisticsSlice
})

// 创建简单的store
const simpleStore = configureStore({
  reducer: rootReducer,
  devTools: process.env.NODE_ENV !== 'production'
})

console.log('简单store初始状态:', simpleStore.getState())

export default simpleStore