// 测试Redux配置的组件
import React from 'react'
import { useSelector } from 'react-redux'

const TestRedux = () => {
  const state = useSelector(state => state)
  
  console.log('TestRedux - 完整Redux状态:', state)
  
  return (
    <div style={{ padding: '20px', fontFamily: 'monospace' }}>
      <h1>Redux状态测试</h1>
      <div>
        <h3>完整状态:</h3>
        <pre>{JSON.stringify(state, null, 2)}</pre>
      </div>
      
      <div>
        <h3>状态键:</h3>
        <ul>
          {Object.keys(state).map(key => (
            <li key={key}>
              <strong>{key}</strong>: {typeof state[key]}
            </li>
          ))}
        </ul>
      </div>
      
      <div>
        <h3>authV2检查:</h3>
        <p>存在: {state.authV2 ? '✅ 是' : '❌ 否'}</p>
        {state.authV2 && (
          <pre>{JSON.stringify(state.authV2, null, 2)}</pre>
        )}
      </div>
    </div>
  )
}

export default TestRedux