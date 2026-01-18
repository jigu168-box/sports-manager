/**
 * 指标卡片组件
 * 带渐变色背景和数字滚动动画
 */
import React, { useEffect, useState } from 'react'
import { Card } from 'antd'
import styles from './styles.module.css'

const MetricCard = ({ 
  title, 
  value, 
  suffix = '', 
  precision = 0,
  icon, 
  gradient,
  color,
  delay = 0 
}) => {
  const [displayValue, setDisplayValue] = useState(0)
  const [isAnimating, setIsAnimating] = useState(false)

  useEffect(() => {
    // 数字滚动动画
    const timer = setTimeout(() => {
      setIsAnimating(true)
      animateValue(0, value, 1000)
    }, delay)

    return () => clearTimeout(timer)
  }, [value, delay])

  const animateValue = (start, end, duration) => {
    const startTime = Date.now()
    const endTime = startTime + duration
    const range = end - start

    const timer = setInterval(() => {
      const now = Date.now()
      const progress = Math.min((now - startTime) / duration, 1)
      
      // 使用easeOutCubic缓动函数
      const easeProgress = 1 - Math.pow(1 - progress, 3)
      const current = start + range * easeProgress

      setDisplayValue(current)

      if (progress >= 1) {
        clearInterval(timer)
        setDisplayValue(end)
      }
    }, 16) // 约60fps
  }

  const formattedValue = precision > 0 
    ? displayValue.toFixed(precision) 
    : Math.round(displayValue)

  return (
    <Card 
      className={`${styles.metricCard} ${isAnimating ? styles.animating : ''}`}
      style={{ background: gradient }}
      bordered={false}
    >
      <div className={styles.cardContent}>
        <div className={styles.iconWrapper} style={{ color }}>
          {icon}
        </div>
        <div className={styles.info}>
          <div className={styles.title}>{title}</div>
          <div className={styles.value}>
            <span className={styles.number}>{formattedValue}</span>
            <span className={styles.suffix}>{suffix}</span>
          </div>
        </div>
      </div>
      
      {/* 装饰性背景图案 */}
      <div className={styles.pattern}></div>
    </Card>
  )
}

export default MetricCard
