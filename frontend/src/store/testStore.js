// 测试Redux store配置
import { configureStore } from '@reduxjs/toolkit'
import { combineReducers } from '@reduxjs/toolkit'

// 简单的测试reducer
const testAuthV2 = (state = { test: 'authV2 works' }, action) => {
  return state
}

const testAuth = (state = { test: 'auth works' }, action) => {
  return state
}

// 测试combineReducers
const testRootReducer = combineReducers({
  auth: testAuth,
  authV2: testAuthV2
})

// 测试store
const testStore = configureStore({
  reducer: testRootReducer
})

console.log('测试store状态:', testStore.getState())

export default testStore