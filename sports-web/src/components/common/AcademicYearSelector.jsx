import React, { useEffect, useState } from 'react'
import { Select, Tag, Space } from 'antd'
import { CalendarOutlined } from '@ant-design/icons'
import { academicService } from '../../services'

const { Option } = Select

/**
 * 学年选择器组件 - 统一的学年筛选组件
 * 
 * @param {Object} props
 * @param {string} props.value - 当前选中的学年
 * @param {function} props.onChange - 学年变化回调
 * @param {boolean} props.showAllOption - 是否显示"全部学年"选项
 * @param {boolean} props.showCurrentTag - 是否显示"当前"标签
 * @param {string} props.placeholder - 占位文本
 * @param {object} props.style - 自定义样式
 * @param {boolean} props.disabled - 是否禁用
 * @param {boolean} props.allowClear - 是否允许清除
 */
const AcademicYearSelector = ({
    value,
    onChange,
    showAllOption = false,
    showCurrentTag = true,
    placeholder = '选择学年',
    style = { width: 160 },
    disabled = false,
    allowClear = false
}) => {
    const [currentYear, setCurrentYear] = useState('')
    const [yearOptions, setYearOptions] = useState([])
    const [loading, setLoading] = useState(false)

    // 生成学年选项（基于当前年份）
    const generateYearOptions = (currentAcademicYear) => {
        const options = []
        let baseYear

        if (currentAcademicYear) {
            baseYear = parseInt(currentAcademicYear.split('-')[0])
        } else {
            const now = new Date()
            baseYear = now.getMonth() >= 8 ? now.getFullYear() : now.getFullYear() - 1
        }

        // 生成前2年到后2年的选项
        for (let i = -2; i <= 2; i++) {
            const year = baseYear + i
            const yearCode = `${year}-${year + 1}`
            options.push({
                value: yearCode,
                label: `${yearCode}学年`,
                isCurrent: yearCode === currentAcademicYear
            })
        }

        return options
    }

    // 获取当前学年
    useEffect(() => {
        const fetchCurrentYear = async () => {
            setLoading(true)
            try {
                const response = await academicService.academicYear.getCurrent()
                const currentYearValue = response.current_academic_year
                setCurrentYear(currentYearValue)
                setYearOptions(generateYearOptions(currentYearValue))

                // 如果没有传入value，默认选中当前学年
                if (!value && onChange) {
                    onChange(currentYearValue)
                }
            } catch (error) {
                console.error('获取当前学年失败:', error)
                // 降级处理：使用计算的学年
                const now = new Date()
                const baseYear = now.getMonth() >= 8 ? now.getFullYear() : now.getFullYear() - 1
                const fallbackYear = `${baseYear}-${baseYear + 1}`
                setCurrentYear(fallbackYear)
                setYearOptions(generateYearOptions(fallbackYear))
            } finally {
                setLoading(false)
            }
        }

        fetchCurrentYear()
    }, [])

    // 处理选择变化
    const handleChange = (selectedValue) => {
        if (onChange) {
            onChange(selectedValue)
        }
    }

    // 渲染选项
    const renderOption = (option) => (
        <Option key={option.value} value={option.value}>
            <Space>
                <span>{option.label}</span>
                {showCurrentTag && option.isCurrent && (
                    <Tag color="blue" style={{ marginLeft: 4, fontSize: 10 }}>当前</Tag>
                )}
            </Space>
        </Option>
    )

    return (
        <Select
            value={value}
            onChange={handleChange}
            placeholder={placeholder}
            style={style}
            disabled={disabled}
            loading={loading}
            allowClear={allowClear}
            suffixIcon={<CalendarOutlined />}
        >
            {showAllOption && (
                <Option value="all">
                    <Space>
                        <span>全部学年</span>
                    </Space>
                </Option>
            )}
            {yearOptions.map(renderOption)}
        </Select>
    )
}

export default AcademicYearSelector
