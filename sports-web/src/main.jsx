import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter as Router } from 'react-router-dom'
import { Provider } from 'react-redux'
import { configureStore, combineReducers } from '@reduxjs/toolkit'
import { ConfigProvider, App as AntdApp } from 'antd'
import './index.css'
import App from './App.jsx'
import ErrorBoundary from './components/ErrorBoundary'
import { antdTheme } from './styles/theme'
import { AcademicYearProvider } from './contexts'

// 国际化配置
import zhCN from 'antd/es/locale/zh_CN'
import dayjs from 'dayjs'
import 'dayjs/locale/zh-cn'

// 设置 dayjs 全局语言
dayjs.locale('zh-cn')

// 导入 reducers
import authSlice from './store/authSlice'
import dataSlice from './store/dataSlice'
import adminSlice from './store/adminSlice'
import physicalTestSlice from './store/physicalTestSlice'
import sportsMeetSlice from './store/sportsMeetSlice'
import classMatchSlice from './store/classMatchSlice'
import statisticsSlice from './store/statisticsSlice'

// 创建简化的store (不使用持久化)
const rootReducer = combineReducers({
  auth: authSlice,
  data: dataSlice,
  admin: adminSlice,
  physicalTest: physicalTestSlice,
  sportsMeet: sportsMeetSlice,
  classMatch: classMatchSlice,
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
    <ConfigProvider theme={antdTheme} locale={zhCN}>
      <AntdApp>
        <AcademicYearProvider>
          <ErrorBoundary>
            <Provider store={store}>
              <Router>
                <App />
              </Router>
            </Provider>
          </ErrorBoundary>
        </AcademicYearProvider>
      </AntdApp>
    </ConfigProvider>
  </StrictMode>,
)
