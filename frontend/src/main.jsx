import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter as Router } from 'react-router-dom'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { combineReducers } from '@reduxjs/toolkit'
import ErrorBoundary from './components/ErrorBoundary'
import './index.css'
import App from './App.jsx'

// 导入 reducers
import authSlice from './store/authSlice'
import authSliceV2 from './store/authSliceV2New' // 添加V2认证
import dataSlice from './store/dataSlice'
import dataSliceV2 from './store/dataSliceV2' // 添加V2数据管理
import adminSliceV2 from './store/adminSliceV2' // 添加V2管理员功能
import physicalTestSlice from './store/physicalTestSlice'
import sportsMeetSlice from './store/sportsMeetSlice'
import statisticsSlice from './store/statisticsSlice'

// 创建简化的store (不使用持久化)
const rootReducer = combineReducers({
  auth: authSlice,
  authV2: authSliceV2, // 添加V2认证状态
  data: dataSlice,
  dataV2: dataSliceV2, // 添加V2数据管理状态
  adminV2: adminSliceV2, // 添加V2管理员功能状态
  physicalTest: physicalTestSlice,
  sportsMeet: sportsMeetSlice,
  statistics: statisticsSlice
})

const store = configureStore({
  reducer: rootReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: [],
      }
    }),
  devTools: process.env.NODE_ENV !== 'production'
})

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ErrorBoundary>
      <Provider store={store}>
        <Router>
          <App />
        </Router>
      </Provider>
    </ErrorBoundary>
  </StrictMode>,
)
