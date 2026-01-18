import React, { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { academicService } from '../services'

/**
 * 全局学年管理 Context
 * 
 * 设计理念：
 * 1. 系统有一个"当前学年"设置（存储在数据库）
 * 2. 所有模块默认显示当前学年的数据
 * 3. 各页面可以临时切换查看其他学年（不影响全局设置）
 * 4. 刷新页面后恢复为系统当前学年
 */

const AcademicYearContext = createContext(null)

export const AcademicYearProvider = ({ children }) => {
    // 系统当前学年（从数据库获取）
    const [systemYear, setSystemYear] = useState('')
    // 临时选择的学年（用于页面临时切换，null表示使用系统学年）
    const [tempYear, setTempYear] = useState(null)
    // 加载状态
    const [loading, setLoading] = useState(true)

    // 获取系统当前学年
    const fetchSystemYear = useCallback(async () => {
        try {
            setLoading(true)
            const response = await academicService.academicYear.getCurrent()
            const year = response.current_academic_year
            setSystemYear(year)
            return year
        } catch (error) {
            console.error('获取系统学年失败:', error)
            // 降级处理：计算当前学年
            const now = new Date()
            const baseYear = now.getMonth() >= 8 ? now.getFullYear() : now.getFullYear() - 1
            const fallbackYear = `${baseYear}-${baseYear + 1}`
            setSystemYear(fallbackYear)
            return fallbackYear
        } finally {
            setLoading(false)
        }
    }, [])

    // 更新系统学年（需要同时更新数据库）
    const updateSystemYear = useCallback(async (newYear) => {
        try {
            await academicService.academicYear.setCurrent(newYear)
            setSystemYear(newYear)
            setTempYear(null) // 清除临时选择
            return true
        } catch (error) {
            console.error('更新系统学年失败:', error)
            return false
        }
    }, [])

    // 临时切换学年（仅当前页面有效）
    const setTemporaryYear = useCallback((year) => {
        // 如果选择的是系统学年或"all"，则清除临时选择
        if (year === systemYear || year === 'all' || !year) {
            setTempYear(year === 'all' ? 'all' : null)
        } else {
            setTempYear(year)
        }
    }, [systemYear])

    // 重置为系统学年
    const resetToSystemYear = useCallback(() => {
        setTempYear(null)
    }, [])

    // 当前有效的学年（临时选择 > 系统学年）
    const currentYear = tempYear === 'all' ? 'all' : (tempYear || systemYear)

    // 是否使用临时学年
    const isUsingTempYear = tempYear !== null && tempYear !== systemYear

    // 初始化
    useEffect(() => {
        fetchSystemYear()
    }, [fetchSystemYear])

    const value = {
        // 状态
        systemYear,          // 系统当前学年
        currentYear,         // 当前有效学年（用于查询）
        loading,             // 加载中
        isUsingTempYear,     // 是否使用临时学年

        // 方法
        fetchSystemYear,     // 重新获取系统学年
        updateSystemYear,    // 更新系统学年（写入数据库）
        setTemporaryYear,    // 临时切换学年
        resetToSystemYear,   // 重置为系统学年
    }

    return (
        <AcademicYearContext.Provider value={value}>
            {children}
        </AcademicYearContext.Provider>
    )
}

// 自定义Hook
export const useAcademicYear = () => {
    const context = useContext(AcademicYearContext)
    if (!context) {
        throw new Error('useAcademicYear must be used within an AcademicYearProvider')
    }
    return context
}

export default AcademicYearContext
