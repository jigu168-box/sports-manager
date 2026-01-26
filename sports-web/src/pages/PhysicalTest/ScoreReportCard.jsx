/**
 * 国家学生体质健康标准 - 成绩登记卡打印组件
 * 完美复刻国家标准附表1-6模版 - 统一表格结构
 */
import React, { useState, useRef, useEffect } from 'react'
import {
    Card, Form, Select, Button, Space, Row, Col, message, Divider,
    Typography, Modal, Switch
} from 'antd'
import {
    PrinterOutlined, TeamOutlined
} from '@ant-design/icons'
import { adminService } from '../../services/admin'
import { QRCodeSVG } from 'qrcode.react'
import './ScoreReportCard.css'

const { Title } = Typography
const { Option } = Select

// 小学1-2年级测试项目
const PRIMARY12_ITEMS = [
    { name: '体重指数（BMI）', unit: '千克/米²' },
    { name: '肺活量', unit: '毫升' },
    { name: '50米跑', unit: '秒' },
    { name: '坐位体前屈', unit: '厘米' },
    { name: '1分钟跳绳', unit: '次' },
]

// 小学3-4年级测试项目
const PRIMARY34_ITEMS = [
    { name: '体重指数（BMI）', unit: '千克/米²' },
    { name: '肺活量', unit: '毫升' },
    { name: '50米跑', unit: '秒' },
    { name: '坐位体前屈', unit: '厘米' },
    { name: '1分钟跳绳', unit: '次' },
    { name: '1分钟仰卧起坐', unit: '次' },
]

// 小学5-6年级测试项目
const PRIMARY56_ITEMS = [
    { name: '体重指数（BMI）', unit: '千克/米²' },
    { name: '肺活量', unit: '毫升' },
    { name: '50米跑', unit: '秒' },
    { name: '坐位体前屈', unit: '厘米' },
    { name: '1分钟跳绳', unit: '次' },
    { name: '1分钟仰卧起坐', unit: '次' },
    { name: '50米×8往返跑', unit: '分·秒' },
]

// 初中/高中测试项目（相同）
const SECONDARY_ITEMS = [
    { name: '体重指数（BMI）', unit: '千克/米²' },
    { name: '肺活量', unit: '毫升' },
    { name: '50米跑', unit: '秒' },
    { name: '坐位体前屈', unit: '厘米' },
    { name: '立定跳远', unit: '厘米' },
    { name: '引体向上（男）/\n1分钟仰卧起坐（女）', unit: '次' },
    { name: '1000米跑（男）/\n800米跑（女）', unit: '分·秒' },
]

// 初中/高中加分项目
const SECONDARY_BONUS_ITEMS = [
    { name: '引体向上（男）/\n1分钟仰卧起坐（女）', unit: '次' },
    { name: '1000米跑（男）/\n800米跑（女）', unit: '分·秒' },
]

// 大学测试项目
const UNIVERSITY_ITEMS = [
    { name: '体重指数（BMI）', unit: '千克/米²' },
    { name: '肺活量', unit: '毫升' },
    { name: '50米跑', unit: '秒' },
    { name: '坐位体前屈', unit: '厘米' },
    { name: '立定跳远', unit: '厘米' },
    { name: '引体向上（男）/\n1分钟仰卧起坐（女）', unit: '次' },
    { name: '1000米跑（男）/\n800米跑（女）', unit: '分·秒' },
]

// 大学加分项目
const UNIVERSITY_BONUS_ITEMS = [
    { name: '引体向上（男）/\n1分钟仰卧起坐（女）', unit: '次' },
    { name: '1000米跑（男）/\n800米跑（女）', unit: '分·秒' },
]

// 成绩数据字段映射 - 将测试项目名称映射到API返回的字段名
const ITEM_FIELD_MAP = {
    '体重指数（BMI）': 'bmi',
    '肺活量': 'vital_capacity',
    '50米跑': 'run_50m',
    '坐位体前屈': 'sit_and_reach',
    '1分钟跳绳': 'skip_rope',
    '1分钟仰卧起坐': 'sit_up',
    '50米×8往返跑': 'run_50m_8x',
    '立定跳远': 'standing_long_jump',
    '引体向上（男）/\n1分钟仰卧起坐（女）': 'pull_up',
    '1000米跑（男）/\n800米跑（女）': 'run_1000m',
}

// 获取成绩数据的辅助函数
const getTestValue = (testData, itemName, field) => {
    if (!testData) return ''
    const fieldName = ITEM_FIELD_MAP[itemName]
    if (!fieldName || !testData[fieldName]) return ''
    const data = testData[fieldName]
    if (field === 'value') return data.value ?? ''
    if (field === 'score') return data.score ?? ''
    if (field === 'grade') return data.grade ?? ''
    if (field === 'bonus') return data.bonus ?? ''
    return ''
}

// 格式化显示值
const formatValue = (value, unit) => {
    if (value === null || value === undefined || value === '') return ''
    // 时间格式处理（分·秒）
    if (unit === '分·秒' && typeof value === 'number') {
        const minutes = Math.floor(value)
        const seconds = Math.round((value - minutes) * 100)
        return `${minutes}'${seconds.toString().padStart(2, '0')}"`
    }
    return value
}

// 等级字母转中文
const gradeToText = (grade) => {
    if (!grade) return ''
    const gradeMap = {
        'A': '优秀',
        'B': '良好',
        'C': '及格',
        'D': '不及格'
    }
    return gradeMap[grade] || grade
}

// 小学1-2年级登记卡模版 - 统一表格结构
const Primary12Template = React.forwardRef(({ student, schoolInfo, showClassTeacher, showSportsTeacher, showQRCode }, ref) => {
    // 获取当前学年的测试数据
    const testData = student?.tests ? Object.values(student.tests)[0] : null
    // 根据年级位置确定数据显示在哪一列（1=一年级, 2=二年级）
    const gradePosition = student?.grade_position || 1

    return (
        <div ref={ref} className="score-card-print">
            <div className="score-card-container">
                <div className="card-header">
                    <h2 className="card-title">《国家学生体质健康标准》登记卡（小学1～2年级样表）</h2>
                </div>

                {/* 学校信息 - 靠右显示 */}
                <div className="school-info-row">
                    <span className="school-label">学校：</span>
                    <span className="school-underline">{schoolInfo?.name || ''}</span>
                </div>

                {/* 统一表格 - 14列结构（每侧7列：单项指标18% + 成绩得分等级32%） */}
                <table className="score-table">
                    <colgroup>
                        {/* 左侧7列 */}
                        <col style={{ width: '18%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.35%' }} />
                        {/* 右侧7列 */}
                        <col style={{ width: '18%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.35%' }} />
                    </colgroup>
                    <tbody>
                        {/* 学生信息行1 - 使用flex布局 */}
                        <tr>
                            <td colSpan="14" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">姓  名</span>
                                    <span className="info-value-wide">{student?.name || ''}</span>
                                    <span className="info-label-narrow">性  别</span>
                                    <span className="info-value-narrow">{student?.gender || ''}</span>
                                    <span className="info-label-wide">学  号</span>
                                    <span className="info-value-wide">{student?.student_no || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 学生信息行2 - 使用flex布局 */}
                        <tr>
                            <td colSpan="14" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">班  级</span>
                                    <span className="info-value-wide">{student?.class_name || ''}</span>
                                    <span className="info-label-narrow">民  族</span>
                                    <span className="info-value-narrow">{student?.ethnicity || ''}</span>
                                    <span className="info-label-wide">出生日期</span>
                                    <span className="info-value-wide">{student?.birthday || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 成绩表头行1 */}
                        <tr className="header-row">
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">一年级</td>
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">二年级</td>
                        </tr>
                        {/* 成绩表头行2 */}
                        <tr className="header-row">
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                        </tr>
                        {/* 测试项目行 */}
                        {PRIMARY12_ITEMS.map((item, index) => (
                            <tr key={index}>
                                <td className="item-cell">
                                    <div>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                {/* 一年级成绩 */}
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? formatValue(getTestValue(testData, item.name, 'value'), item.unit) : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? getTestValue(testData, item.name, 'score') : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? getTestValue(testData, item.name, 'grade') : ''}</td>
                                <td className="item-cell">
                                    <div>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                {/* 二年级成绩 */}
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? formatValue(getTestValue(testData, item.name, 'value'), item.unit) : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? getTestValue(testData, item.name, 'score') : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? getTestValue(testData, item.name, 'grade') : ''}</td>
                            </tr>
                        ))}
                        {/* 标准分行 */}
                        <tr className="highlight-row">
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell">{gradePosition === 1 ? testData?.total_score : ''}</td>
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell">{gradePosition === 2 ? testData?.total_score : ''}</td>
                        </tr>
                        {/* 加分指标表头 */}
                        <tr className="header-row">
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                        </tr>
                        {/* 加分项目行 */}
                        <tr>
                            <td className="item-cell">
                                <div>1分钟跳绳</div>
                                <div className="unit-text">（单位：次）</div>
                            </td>
                            <td colSpan="3" className="score-cell">{gradePosition === 1 ? getTestValue(testData, '1分钟跳绳', 'value') : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 1 ? (testData?.skip_rope?.bonus || testData?.bonus_score || 0) : ''}</td>
                            <td className="item-cell">
                                <div>1分钟跳绳</div>
                                <div className="unit-text">（单位：次）</div>
                            </td>
                            <td colSpan="3" className="score-cell">{gradePosition === 2 ? getTestValue(testData, '1分钟跳绳', 'value') : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 2 ? (testData?.skip_rope?.bonus || testData?.bonus_score || 0) : ''}</td>
                        </tr>
                        {/* 学年总分 */}
                        <tr>
                            <td className="section-label">学年总分</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 1 ? testData?.composite_score : ''}</td>
                            <td className="section-label">学年总分</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 2 ? testData?.composite_score : ''}</td>
                        </tr>
                        {/* 等级评定 */}
                        <tr>
                            <td className="section-label">等级评定</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 1 ? gradeToText(testData?.grade) : ''}</td>
                            <td className="section-label">等级评定</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 2 ? gradeToText(testData?.grade) : ''}</td>
                        </tr>
                        {/* 体育教师签字 */}
                        <tr>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showSportsTeacher && gradePosition === 1 ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showSportsTeacher && gradePosition === 2 ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        {/* 班主任签字 */}
                        <tr>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showClassTeacher && gradePosition === 1 ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showClassTeacher && gradePosition === 2 ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        {/* 家长签字 */}
                        <tr>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="6" className="summary-value"></td>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="6" className="summary-value"></td>
                        </tr>
                    </tbody>
                </table>

                <div className="card-footer">
                    {showQRCode && student?.student_no && (
                        <div className="qrcode-container-footer">
                            <QRCodeSVG value={student.student_no} size={60} renderAs="svg" />
                            <div className="qrcode-label">{student.student_no}</div>
                        </div>
                    )}
                    <div className="stamp-area">学校签章：</div>
                    <div className="date-area">{new Date().getFullYear()}年{new Date().getMonth() + 1}月{new Date().getDate()}日</div>
                </div>
            </div>
        </div>
    )
})

// 小学3-4年级登记卡模版 - 14列统一表格结构
const Primary34Template = React.forwardRef(({ student, schoolInfo, showClassTeacher, showSportsTeacher, showQRCode }, ref) => {
    // 获取当前学年的测试数据
    const testData = student?.tests ? Object.values(student.tests)[0] : null
    // 根据年级位置确定数据显示在哪一列（1=三年级, 2=四年级）
    const gradePosition = student?.grade_position || 1

    return (
        <div ref={ref} className="score-card-print">
            <div className="score-card-container">
                <div className="card-header">
                    <h2 className="card-title">《国家学生体质健康标准》登记卡（小学3～4年级样表）</h2>
                </div>

                <div className="school-info-row">
                    <span className="school-label">学校：</span>
                    <span className="school-underline">{schoolInfo?.name || ''}</span>
                </div>

                {/* 统一表格 - 14列结构 */}
                <table className="score-table">
                    <colgroup>
                        {/* 左侧7列 */}
                        <col style={{ width: '18%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.35%' }} />
                        {/* 右侧7列 */}
                        <col style={{ width: '18%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.33%' }} />
                        <col style={{ width: '5.35%' }} />
                    </colgroup>
                    <tbody>
                        {/* 学生信息行1 */}
                        <tr>
                            <td colSpan="14" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">姓  名</span>
                                    <span className="info-value-wide">{student?.name || ''}</span>
                                    <span className="info-label-narrow">性  别</span>
                                    <span className="info-value-narrow">{student?.gender || ''}</span>
                                    <span className="info-label-wide">学  号</span>
                                    <span className="info-value-wide">{student?.student_no || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 学生信息行2 */}
                        <tr>
                            <td colSpan="14" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">班  级</span>
                                    <span className="info-value-wide">{student?.class_name || ''}</span>
                                    <span className="info-label-narrow">民  族</span>
                                    <span className="info-value-narrow">{student?.ethnicity || ''}</span>
                                    <span className="info-label-wide">出生日期</span>
                                    <span className="info-value-wide">{student?.birthday || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 成绩表头行1 */}
                        <tr className="header-row">
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">三年级</td>
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">四年级</td>
                        </tr>
                        {/* 成绩表头行2 */}
                        <tr className="header-row">
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                        </tr>
                        {/* 测试项目行 */}
                        {PRIMARY34_ITEMS.map((item, index) => (
                            <tr key={index}>
                                <td className="item-cell">
                                    <div>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                {/* 三年级成绩 */}
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? formatValue(getTestValue(testData, item.name, 'value'), item.unit) : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? getTestValue(testData, item.name, 'score') : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? getTestValue(testData, item.name, 'grade') : ''}</td>
                                <td className="item-cell">
                                    <div>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                {/* 四年级成绩 */}
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? formatValue(getTestValue(testData, item.name, 'value'), item.unit) : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? getTestValue(testData, item.name, 'score') : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? getTestValue(testData, item.name, 'grade') : ''}</td>
                            </tr>
                        ))}
                        {/* 标准分行 */}
                        <tr className="highlight-row">
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell">{gradePosition === 1 ? testData?.total_score : ''}</td>
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell">{gradePosition === 2 ? testData?.total_score : ''}</td>
                        </tr>
                        {/* 加分指标表头 */}
                        <tr className="header-row">
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                        </tr>
                        {/* 加分项目行 */}
                        <tr>
                            <td className="item-cell">
                                <div>1分钟跳绳</div>
                                <div className="unit-text">（单位：次）</div>
                            </td>
                            <td colSpan="3" className="score-cell">{gradePosition === 1 ? getTestValue(testData, '1分钟跳绳', 'value') : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 1 ? (testData?.skip_rope?.bonus || testData?.bonus_score || 0) : ''}</td>
                            <td className="item-cell">
                                <div>1分钟跳绳</div>
                                <div className="unit-text">（单位：次）</div>
                            </td>
                            <td colSpan="3" className="score-cell">{gradePosition === 2 ? getTestValue(testData, '1分钟跳绳', 'value') : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 2 ? (testData?.skip_rope?.bonus || testData?.bonus_score || 0) : ''}</td>
                        </tr>
                        {/* 学年总分 */}
                        <tr>
                            <td className="section-label">学年总分</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 1 ? testData?.composite_score : ''}</td>
                            <td className="section-label">学年总分</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 2 ? testData?.composite_score : ''}</td>
                        </tr>
                        {/* 等级评定 */}
                        <tr>
                            <td className="section-label">等级评定</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 1 ? gradeToText(testData?.grade) : ''}</td>
                            <td className="section-label">等级评定</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 2 ? gradeToText(testData?.grade) : ''}</td>
                        </tr>
                        {/* 体育教师签字 */}
                        <tr>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showSportsTeacher && gradePosition === 1 ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showSportsTeacher && gradePosition === 2 ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        {/* 班主任签字 */}
                        <tr>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showClassTeacher && gradePosition === 1 ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="6" className="summary-value">
                                <span className="signature-text">{showClassTeacher && gradePosition === 2 ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        {/* 家长签字 */}
                        <tr>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="6" className="summary-value"></td>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="6" className="summary-value"></td>
                        </tr>
                    </tbody>
                </table>

                <div className="card-footer">
                    {showQRCode && student?.student_no && (
                        <div className="qrcode-container-footer">
                            <QRCodeSVG value={student.student_no} size={60} renderAs="svg" />
                            <div className="qrcode-label">{student.student_no}</div>
                        </div>
                    )}
                    <div className="stamp-area">学校签章：</div>
                    <div className="date-area">{new Date().getFullYear()}年{new Date().getMonth() + 1}月{new Date().getDate()}日</div>
                </div>
            </div>
        </div>
    )
})

// 小学5-6年级登记卡模版 - 统一表格结构（含毕业成绩列）
// 9列结构：单项指标(1) + 五年级(3) + 六年级(3) + 毕业成绩(2)
const Primary56Template = React.forwardRef(({ student, schoolInfo, showClassTeacher, showSportsTeacher, showQRCode }, ref) => {
    // 获取当前学年的测试数据
    const testData = student?.tests ? Object.values(student.tests)[0] : null
    // 根据年级位置确定数据显示在哪一列（1=五年级, 2=六年级）
    const gradePosition = student?.grade_position || 1

    return (
        <div ref={ref} className="score-card-print">
            <div className="score-card-container">
                <div className="card-header">
                    <h2 className="card-title">《国家学生体质健康标准》登记卡（小学5～6年级样表）</h2>
                </div>

                <div className="school-info-row">
                    <span className="school-label">学校：</span>
                    <span className="school-underline">{schoolInfo?.name || ''}</span>
                </div>

                {/* 统一表格 - 15列结构：单项指标(1) + 五年级(6) + 六年级(6) + 毕业成绩(2) */}
                <table className="score-table">
                    <colgroup>
                        <col style={{ width: '18%' }} />
                        {/* 五年级6列 */}
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        {/* 六年级6列 */}
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        <col style={{ width: '4.5%' }} />
                        {/* 毕业成绩2列 */}
                        <col style={{ width: '9%' }} />
                        <col style={{ width: '9%' }} />
                    </colgroup>
                    <tbody>
                        {/* 学生信息行1 */}
                        <tr>
                            <td colSpan="15" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">姓  名</span>
                                    <span className="info-value-wide">{student?.name || ''}</span>
                                    <span className="info-label-narrow">性  别</span>
                                    <span className="info-value-narrow">{student?.gender || ''}</span>
                                    <span className="info-label-wide">学  号</span>
                                    <span className="info-value-wide">{student?.student_no || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 学生信息行2 */}
                        <tr>
                            <td colSpan="15" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">班  级</span>
                                    <span className="info-value-wide">{student?.class_name || ''}</span>
                                    <span className="info-label-narrow">民  族</span>
                                    <span className="info-value-narrow">{student?.ethnicity || ''}</span>
                                    <span className="info-label-wide">出生日期</span>
                                    <span className="info-value-wide">{student?.birthday || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 成绩表头行1 */}
                        <tr className="header-row">
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">五年级</td>
                            <td colSpan="6" className="year-header">六年级</td>
                            <td colSpan="2" className="year-header">毕业成绩</td>
                        </tr>
                        {/* 成绩表头行2 */}
                        <tr className="header-row">
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td className="sub-header">得分</td>
                            <td className="sub-header">等级</td>
                        </tr>
                        {/* 测试项目行 - 第一行带毕业成绩rowSpan */}
                        {PRIMARY56_ITEMS.map((item, index) => (
                            <tr key={index}>
                                <td className="item-cell">
                                    <div>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                {/* 五年级成绩 */}
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? formatValue(getTestValue(testData, item.name, 'value'), item.unit) : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? getTestValue(testData, item.name, 'score') : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 1 ? getTestValue(testData, item.name, 'grade') : ''}</td>
                                {/* 六年级成绩 */}
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? formatValue(getTestValue(testData, item.name, 'value'), item.unit) : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? getTestValue(testData, item.name, 'score') : ''}</td>
                                <td colSpan="2" className="score-cell">{gradePosition === 2 ? getTestValue(testData, item.name, 'grade') : ''}</td>
                                {/* 第一个项目行使用rowSpan合并毕业成绩列（向下合并12行） */}
                                {index === 0 && (
                                    <>
                                        <td rowSpan="12" className="score-cell" style={{ textAlign: 'center', verticalAlign: 'middle' }}>
                                            {gradePosition === 2 ? student?.graduation_score || '' : ''}
                                        </td>
                                        <td rowSpan="12" className="score-cell" style={{ textAlign: 'center', verticalAlign: 'middle' }}>
                                            {gradePosition === 2 ? student?.graduation_grade || '' : ''}
                                        </td>
                                    </>
                                )}
                            </tr>
                        ))}
                        {/* 标准分行 */}
                        <tr className="highlight-row">
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell">{gradePosition === 1 ? testData?.total_score : ''}</td>
                            <td colSpan="6" className="score-cell">{gradePosition === 2 ? testData?.total_score : ''}</td>
                        </tr>
                        {/* 加分指标表头 - 成绩/附加分等宽，各colspan=3 */}
                        <tr className="header-row">
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                        </tr>
                        {/* 加分项目行 */}
                        <tr>
                            <td className="item-cell">
                                <div>1分钟跳绳</div>
                                <div className="unit-text">（单位：次）</div>
                            </td>
                            <td colSpan="3" className="score-cell">{gradePosition === 1 ? getTestValue(testData, '1分钟跳绳', 'value') : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 1 ? (testData?.skip_rope?.bonus || testData?.bonus_score || 0) : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 2 ? getTestValue(testData, '1分钟跳绳', 'value') : ''}</td>
                            <td colSpan="3" className="score-cell">{gradePosition === 2 ? (testData?.skip_rope?.bonus || testData?.bonus_score || 0) : ''}</td>
                        </tr>
                        {/* 学年总分 */}
                        <tr>
                            <td className="section-label">学年总分</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 1 ? testData?.composite_score : ''}</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 2 ? testData?.composite_score : ''}</td>
                        </tr>
                        {/* 等级评定 */}
                        <tr>
                            <td className="section-label">等级评定</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 1 ? gradeToText(testData?.grade) : ''}</td>
                            <td colSpan="6" className="summary-value">{gradePosition === 2 ? gradeToText(testData?.grade) : ''}</td>
                        </tr>
                        {/* 体育教师签字 */}
                        <tr>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="14" className="summary-value">
                                <span className="signature-text">{showSportsTeacher ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        {/* 班主任签字 */}
                        <tr>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="14" className="summary-value">
                                <span className="signature-text">{showClassTeacher ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        {/* 家长签字 */}
                        <tr>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="14" className="summary-value"></td>
                        </tr>
                    </tbody>
                </table>

                <div className="card-footer">
                    {showQRCode && student?.student_no && (
                        <div className="qrcode-container-footer">
                            <QRCodeSVG value={student.student_no} size={60} renderAs="svg" />
                            <div className="qrcode-label">{student.student_no}</div>
                        </div>
                    )}
                    <div className="stamp-area">学校签章：</div>
                    <div className="date-area">{new Date().getFullYear()}年{new Date().getMonth() + 1}月{new Date().getDate()}日</div>
                </div>
            </div>
        </div>
    )
})

// 初中登记卡模版（附表4）- 21列结构：单项指标(1) + 初一(6) + 初二(6) + 初三(6) + 毕业成绩(2)
const MiddleSchoolTemplate = React.forwardRef(({ student, schoolInfo, showClassTeacher, showSportsTeacher, showQRCode }, ref) => {
    // 计算rowSpan: 7项目 + 1标准分 + 1加分表头 + 2加分项目 + 1学年总分 + 1等级评定 = 13行
    const graduationRowSpan = 13
    // 获取当前学年的测试数据
    const testData = student?.tests ? Object.values(student.tests)[0] : null
    // 根据年级位置确定数据显示在哪一列（1=初一, 2=初二, 3=初三）
    const gradePosition = student?.grade_position || 1

    return (
        <div ref={ref} className="score-card-print landscape">
            <div className="score-card-container">
                <div className="card-header">
                    <h2 className="card-title">《国家学生体质健康标准》登记卡（初中样表）</h2>
                </div>

                <div className="school-info-row">
                    <span className="school-label">学校：</span>
                    <span className="school-underline">{schoolInfo?.name || ''}</span>
                </div>

                <table className="score-table">
                    <colgroup>
                        <col style={{ width: '16%' }} />
                        {/* 初一6列 */}
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        {/* 初二6列 */}
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        {/* 初三6列 */}
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        {/* 毕业成绩2列 */}
                        <col style={{ width: '6%' }} /><col style={{ width: '6%' }} />
                    </colgroup>
                    <tbody>
                        {/* 学生信息行1 */}
                        <tr>
                            <td colSpan="21" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">姓  名</span>
                                    <span className="info-value-wide">{student?.name || ''}</span>
                                    <span className="info-label-narrow">性  别</span>
                                    <span className="info-value-narrow">{student?.gender || ''}</span>
                                    <span className="info-label-wide">学  号</span>
                                    <span className="info-value-wide">{student?.student_no || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 学生信息行2 */}
                        <tr>
                            <td colSpan="21" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">班  级</span>
                                    <span className="info-value-wide">{student?.class_name || ''}</span>
                                    <span className="info-label-narrow">民  族</span>
                                    <span className="info-value-narrow">{student?.ethnicity || ''}</span>
                                    <span className="info-label-wide">出生日期</span>
                                    <span className="info-value-wide">{student?.birthday || ''}</span>
                                </div>
                            </td>
                        </tr>
                        {/* 成绩表头行1 */}
                        <tr className="header-row">
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">初一</td>
                            <td colSpan="6" className="year-header">初二</td>
                            <td colSpan="6" className="year-header">初三</td>
                            <td colSpan="2" className="year-header">毕业成绩</td>
                        </tr>
                        {/* 成绩表头行2 */}
                        <tr className="header-row">
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td className="sub-header">得分</td>
                            <td className="sub-header">等级</td>
                        </tr>
                        {/* 测试项目行 */}
                        {SECONDARY_ITEMS.map((item, index) => (
                            <tr key={index}>
                                <td className="item-cell">
                                    <div style={{ whiteSpace: 'pre-line' }}>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                {index === 0 && (
                                    <>
                                        <td rowSpan={graduationRowSpan} className="score-cell" style={{ textAlign: 'center', verticalAlign: 'middle' }}>
                                            {gradePosition === 3 ? student?.graduation_score || '' : ''}
                                        </td>
                                        <td rowSpan={graduationRowSpan} className="score-cell" style={{ textAlign: 'center', verticalAlign: 'middle' }}>
                                            {gradePosition === 3 ? student?.graduation_grade || '' : ''}
                                        </td>
                                    </>
                                )}
                            </tr>
                        ))}
                        {/* 标准分行 */}
                        <tr className="highlight-row">
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                        </tr>
                        {/* 加分指标表头 */}
                        <tr className="header-row">
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                        </tr>
                        {/* 加分项目行 */}
                        {SECONDARY_BONUS_ITEMS.map((item, index) => (
                            <tr key={`bonus-${index}`}>
                                <td className="item-cell">
                                    <div style={{ whiteSpace: 'pre-line' }}>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                            </tr>
                        ))}
                        {/* 学年总分 */}
                        <tr>
                            <td className="section-label">学年总分</td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                        </tr>
                        {/* 等级评定 */}
                        <tr>
                            <td className="section-label">等级评定</td>
                            <td colSpan="18" className="summary-value"></td>
                        </tr>
                        {/* 签字行 */}
                        <tr>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="20" className="summary-value">
                                <span className="signature-text">{showSportsTeacher ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        <tr>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="20" className="summary-value">
                                <span className="signature-text">{showClassTeacher ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        <tr>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="20" className="summary-value"></td>
                        </tr>
                    </tbody>
                </table>

                <div className="card-footer">
                    {showQRCode && student?.student_no && (
                        <div className="qrcode-container-footer">
                            <QRCodeSVG value={student.student_no} size={60} renderAs="svg" />
                            <div className="qrcode-label">{student.student_no}</div>
                        </div>
                    )}
                    <div className="stamp-area">学校签章：</div>
                    <div className="date-area">{new Date().getFullYear()}年{new Date().getMonth() + 1}月{new Date().getDate()}日</div>
                </div>
            </div>
        </div>
    )
})

// 高中登记卡模版（附表5）- 结构与初中相同
const HighSchoolTemplate = React.forwardRef(({ student, schoolInfo, showClassTeacher, showSportsTeacher, showQRCode }, ref) => {
    const graduationRowSpan = 13
    // 获取当前学年的测试数据
    const testData = student?.tests ? Object.values(student.tests)[0] : null
    // 根据年级位置确定数据显示在哪一列（1=高一, 2=高二, 3=高三）
    const gradePosition = student?.grade_position || 1

    return (
        <div ref={ref} className="score-card-print landscape">
            <div className="score-card-container">
                <div className="card-header">
                    <h2 className="card-title">《国家学生体质健康标准》登记卡（高中样表）</h2>
                </div>

                <div className="school-info-row">
                    <span className="school-label">学校：</span>
                    <span className="school-underline">{schoolInfo?.name || ''}</span>
                </div>

                <table className="score-table">
                    <colgroup>
                        <col style={{ width: '16%' }} />
                        {/* 高一6列 */}
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        {/* 高二6列 */}
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        {/* 高三6列 */}
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        <col style={{ width: '4%' }} /><col style={{ width: '4%' }} />
                        {/* 毕业成绩2列 */}
                        <col style={{ width: '6%' }} /><col style={{ width: '6%' }} />
                    </colgroup>
                    <tbody>
                        <tr>
                            <td colSpan="21" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">姓  名</span>
                                    <span className="info-value-wide">{student?.name || ''}</span>
                                    <span className="info-label-narrow">性  别</span>
                                    <span className="info-value-narrow">{student?.gender || ''}</span>
                                    <span className="info-label-wide">学  号</span>
                                    <span className="info-value-wide">{student?.student_no || ''}</span>
                                </div>
                            </td>
                        </tr>
                        <tr>
                            <td colSpan="21" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">班  级</span>
                                    <span className="info-value-wide">{student?.class_name || ''}</span>
                                    <span className="info-label-narrow">民  族</span>
                                    <span className="info-value-narrow">{student?.ethnicity || ''}</span>
                                    <span className="info-label-wide">出生日期</span>
                                    <span className="info-value-wide">{student?.birthday || ''}</span>
                                </div>
                            </td>
                        </tr>
                        <tr className="header-row">
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">高一</td>
                            <td colSpan="6" className="year-header">高二</td>
                            <td colSpan="6" className="year-header">高三</td>
                            <td colSpan="2" className="year-header">毕业成绩</td>
                        </tr>
                        <tr className="header-row">
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td className="sub-header">得分</td>
                            <td className="sub-header">等级</td>
                        </tr>
                        {SECONDARY_ITEMS.map((item, index) => (
                            <tr key={index}>
                                <td className="item-cell">
                                    <div style={{ whiteSpace: 'pre-line' }}>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                {index === 0 && (
                                    <>
                                        <td rowSpan={graduationRowSpan} className="score-cell" style={{ textAlign: 'center', verticalAlign: 'middle' }}>
                                            {gradePosition === 3 ? student?.graduation_score || '' : ''}
                                        </td>
                                        <td rowSpan={graduationRowSpan} className="score-cell" style={{ textAlign: 'center', verticalAlign: 'middle' }}>
                                            {gradePosition === 3 ? student?.graduation_grade || '' : ''}
                                        </td>
                                    </>
                                )}
                            </tr>
                        ))}
                        <tr className="highlight-row">
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                        </tr>
                        <tr className="header-row">
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                        </tr>
                        {SECONDARY_BONUS_ITEMS.map((item, index) => (
                            <tr key={`bonus-${index}`}>
                                <td className="item-cell">
                                    <div style={{ whiteSpace: 'pre-line' }}>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                            </tr>
                        ))}
                        <tr>
                            <td className="summary-label">学年总分</td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                        </tr>
                        <tr>
                            <td className="summary-label">等级评定</td>
                            <td colSpan="18" className="summary-value"></td>
                        </tr>
                        <tr>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="20" className="summary-value">
                                <span className="signature-text">{showSportsTeacher ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        <tr>
                            <td className="summary-label">班主任签字</td>
                            <td colSpan="20" className="summary-value">
                                <span className="signature-text">{showClassTeacher ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        <tr>
                            <td className="summary-label">家长签字</td>
                            <td colSpan="20" className="summary-value"></td>
                        </tr>
                    </tbody>
                </table>

                <div className="card-footer">
                    {showQRCode && student?.student_no && (
                        <div className="qrcode-container-footer">
                            <QRCodeSVG value={student.student_no} size={60} renderAs="svg" />
                            <div className="qrcode-label">{student.student_no}</div>
                        </div>
                    )}
                    <div className="stamp-area">学校签章：</div>
                    <div className="date-area">{new Date().getFullYear()}年{new Date().getMonth() + 1}月{new Date().getDate()}日</div>
                </div>
            </div>
        </div>
    )
})

// 大学登记卡模版（附表6）- 27列结构：单项指标(1) + 大一(6) + 大二(6) + 大三(6) + 大四(6) + 毕业成绩(2)
const UniversityTemplate = React.forwardRef(({ student, schoolInfo, showClassTeacher, showSportsTeacher, showQRCode }, ref) => {
    // 计算rowSpan: 7项目 + 1标准分 + 1加分表头 + 2加分项目 + 1学年总分 + 1等级评定 = 13行
    const graduationRowSpan = 13
    return (
        <div ref={ref} className="score-card-print landscape">
            <div className="score-card-container">
                <div className="card-header">
                    <h2 className="card-title">《国家学生体质健康标准》登记卡（大学样表）</h2>
                </div>

                <div className="school-info-row">
                    <span className="school-label">学校：</span>
                    <span className="school-underline">{schoolInfo?.name || ''}</span>
                </div>

                <table className="score-table">
                    <colgroup>
                        <col style={{ width: '14%' }} />
                        {/* 大一6列 */}
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        {/* 大二6列 */}
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        {/* 大三6列 */}
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        {/* 大四6列 */}
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        <col style={{ width: '3%' }} /><col style={{ width: '3%' }} />
                        {/* 毕业成绩2列 */}
                        <col style={{ width: '5%' }} /><col style={{ width: '5%' }} />
                    </colgroup>
                    <tbody>
                        <tr>
                            <td colSpan="27" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">姓  名</span>
                                    <span className="info-value-wide">{student?.name || ''}</span>
                                    <span className="info-label-narrow">性  别</span>
                                    <span className="info-value-narrow">{student?.gender || ''}</span>
                                    <span className="info-label-wide">学  号</span>
                                    <span className="info-value-wide">{student?.student_no || ''}</span>
                                </div>
                            </td>
                        </tr>
                        <tr>
                            <td colSpan="27" className="flex-cell">
                                <div className="info-flex-row">
                                    <span className="info-label-narrow">院（系）</span>
                                    <span className="info-value-wide">{student?.department || ''}</span>
                                    <span className="info-label-narrow">民  族</span>
                                    <span className="info-value-narrow">{student?.ethnicity || ''}</span>
                                    <span className="info-label-wide">出生日期</span>
                                    <span className="info-value-wide">{student?.birthday || ''}</span>
                                </div>
                            </td>
                        </tr>
                        <tr className="header-row">
                            <td rowSpan="2" className="section-header">单项指标</td>
                            <td colSpan="6" className="year-header">大一</td>
                            <td colSpan="6" className="year-header">大二</td>
                            <td colSpan="6" className="year-header">大三</td>
                            <td colSpan="6" className="year-header">大四</td>
                            <td colSpan="2" className="year-header">毕业成绩</td>
                        </tr>
                        <tr className="header-row">
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td colSpan="2" className="sub-header">成绩</td>
                            <td colSpan="2" className="sub-header">得分</td>
                            <td colSpan="2" className="sub-header">等级</td>
                            <td className="sub-header">得分</td>
                            <td className="sub-header">等级</td>
                        </tr>
                        {UNIVERSITY_ITEMS.map((item, index) => (
                            <tr key={index}>
                                <td className="item-cell">
                                    <div style={{ whiteSpace: 'pre-line' }}>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                <td colSpan="2" className="score-cell"></td>
                                {index === 0 && (
                                    <>
                                        <td rowSpan={graduationRowSpan} className="score-cell"></td>
                                        <td rowSpan={graduationRowSpan} className="score-cell"></td>
                                    </>
                                )}
                            </tr>
                        ))}
                        <tr className="highlight-row">
                            <td className="section-label">标准分</td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                            <td colSpan="6" className="score-cell"></td>
                        </tr>
                        <tr className="header-row">
                            <td className="section-header">加分指标</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                            <td colSpan="3" className="sub-header">成绩</td>
                            <td colSpan="3" className="sub-header">附加分</td>
                        </tr>
                        {UNIVERSITY_BONUS_ITEMS.map((item, index) => (
                            <tr key={`bonus-${index}`}>
                                <td className="item-cell">
                                    <div style={{ whiteSpace: 'pre-line' }}>{item.name}</div>
                                    <div className="unit-text">（单位：{item.unit}）</div>
                                </td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                                <td colSpan="3" className="score-cell"></td>
                            </tr>
                        ))}
                        <tr>
                            <td className="summary-label">学年总分</td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                            <td colSpan="6" className="summary-value"></td>
                        </tr>
                        <tr>
                            <td className="summary-label">等级评定</td>
                            <td colSpan="24" className="summary-value"></td>
                        </tr>
                        <tr>
                            <td className="summary-label">体育教师签字</td>
                            <td colSpan="26" className="summary-value">
                                <span className="signature-text">{showSportsTeacher ? (student?.sports_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                        <tr>
                            <td className="summary-label">辅导员签字</td>
                            <td colSpan="26" className="summary-value">
                                <span className="signature-text">{showClassTeacher ? (student?.class_teacher_name || '') : ''}</span>
                            </td>
                        </tr>
                    </tbody>
                </table>

                <div className="card-footer">
                    {showQRCode && student?.student_no && (
                        <div className="qrcode-container-footer">
                            <QRCodeSVG value={student.student_no} size={60} renderAs="svg" />
                            <div className="qrcode-label">{student.student_no}</div>
                        </div>
                    )}
                    <div className="stamp-area">学校签章：</div>
                    <div className="date-area">{new Date().getFullYear()}年{new Date().getMonth() + 1}月{new Date().getDate()}日</div>
                </div>
            </div>
        </div>
    )
})

// 免予执行申请表（附表7）
const ExemptionApplicationTemplate = React.forwardRef(({ student, schoolInfo }, ref) => {
    return (
        <div ref={ref} className="score-card-print">
            <div className="score-card-container">
                <div className="card-header">

                    <h2 className="card-title">免予执行《国家学生体质健康标准》申请表（样表）</h2>
                </div>

                <table className="score-table exemption-table">
                    <colgroup>
                        <col style={{ width: '15%' }} />
                        <col style={{ width: '18%' }} />
                        <col style={{ width: '15%' }} />
                        <col style={{ width: '18%' }} />
                        <col style={{ width: '15%' }} />
                        <col style={{ width: '19%' }} />
                    </colgroup>
                    <tbody>
                        {/* 学生信息行1 */}
                        <tr>
                            <td className="info-label">姓    名</td>
                            <td className="info-value">{student?.name || ''}</td>
                            <td className="info-label">性    别</td>
                            <td className="info-value">{student?.gender || ''}</td>
                            <td className="info-label">学    号</td>
                            <td className="info-value">{student?.education_id || ''}</td>
                        </tr>
                        {/* 学生信息行2 */}
                        <tr>
                            <td className="info-label">班  级<br />/院（系）</td>
                            <td className="info-value">{student?.class_name || student?.department || ''}</td>
                            <td className="info-label">民    族</td>
                            <td className="info-value">{student?.ethnicity || ''}</td>
                            <td className="info-label">出生日期</td>
                            <td className="info-value">{student?.birthday || ''}</td>
                        </tr>
                        {/* 原因区域 */}
                        <tr>
                            <td className="reason-label">原因</td>
                            <td colSpan="5" className="reason-content">
                                <div className="reason-area"></div>
                                <div className="applicant-row">
                                    <span>申请人：</span>
                                </div>
                                <div className="date-row">
                                    <span>年    月    日</span>
                                </div>
                            </td>
                        </tr>
                        {/* 签字行 */}
                        <tr>
                            <td colSpan="3" className="signature-cell">
                                <div className="signature-label">体育教师签字</div>
                                <div className="signature-area"></div>
                            </td>
                            <td colSpan="3" className="signature-cell">
                                <div className="signature-label">家长签字</div>
                                <div className="signature-area"></div>
                            </td>
                        </tr>
                        {/* 学校意见区域 */}
                        <tr>
                            <td className="opinion-label">学校体育部门意见</td>
                            <td colSpan="5" className="opinion-content">
                                <div className="opinion-area"></div>
                                <div className="stamp-row">
                                    <span>学校签章：</span>
                                </div>
                                <div className="date-row">
                                    <span>年    月    日</span>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>

                <div className="exemption-note">
                    注：中等职业学校及普通高等学校的学生，"家长签字"由学生本人签字。
                </div>
            </div>
        </div>
    )
})

// 主组件
const ScoreReportCard = () => {
    // 筛选条件状态
    const [academicYear, setAcademicYear] = useState(null)
    const [gradeCode, setGradeCode] = useState(null)
    const [classId, setClassId] = useState(null)

    // 数据状态
    const [classes, setClasses] = useState([])
    const [students, setStudents] = useState([])
    const [selectedStudentIds, setSelectedStudentIds] = useState([])
    const [printData, setPrintData] = useState([])
    const [loading, setLoading] = useState(false)

    // 学校信息
    const [schoolInfo, setSchoolInfo] = useState({ name: '' })

    // 教师签名开关
    const [showClassTeacher, setShowClassTeacher] = useState(false)  // 班主任签名
    const [showSportsTeacher, setShowSportsTeacher] = useState(false)  // 体育老师签名
    const [showQRCode, setShowQRCode] = useState(false)  // 二维码显示开关
    // 获取学校信息
    useEffect(() => {
        const fetchSchoolInfo = async () => {
            try {
                const data = await adminService.school.getInfo()
                if (data) {
                    setSchoolInfo({ name: data.schoolName || '' })
                }
            } catch (error) {
                console.error('获取学校信息失败:', error)
            }
        }
        fetchSchoolInfo()
    }, [])

    const printRef = useRef()

    const currentYear = new Date().getFullYear()
    const academicYears = [
        `${currentYear}-${currentYear + 1}`,
        `${currentYear - 1}-${currentYear}`,
        `${currentYear - 2}-${currentYear - 1}`,
    ]

    const gradeOptions = [
        { code: '11', name: '一年级' }, { code: '12', name: '二年级' },
        { code: '13', name: '三年级' }, { code: '14', name: '四年级' },
        { code: '15', name: '五年级' }, { code: '16', name: '六年级' },
        { code: '21', name: '初一' }, { code: '22', name: '初二' }, { code: '23', name: '初三' },
        { code: '31', name: '高一' }, { code: '32', name: '高二' }, { code: '33', name: '高三' },
        { code: '41', name: '大一' }, { code: '42', name: '大二' },
        { code: '43', name: '大三' }, { code: '44', name: '大四' },
    ]

    const fetchClasses = async () => {
        try {
            const params = new URLSearchParams()
            if (academicYear) params.append('academic_year', academicYear)
            if (gradeCode) params.append('grade', gradeCode)

            const response = await fetch(`/api/academic/classes?${params.toString()}`, {
                headers: { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
            })
            if (response.ok) {
                const data = await response.json()
                setClasses(data.items || data.data || [])
            }
        } catch (error) {
            console.error('获取班级列表失败:', error)
        }
    }

    const fetchPrintData = async () => {
        if (!classId) {
            message.warning('请先选择班级')
            return
        }

        setLoading(true)
        try {
            const params = new URLSearchParams()
            params.append('class_id', classId)
            if (academicYear) params.append('academic_year', academicYear)

            const response = await fetch(`/api/sports/tests/print-data?${params.toString()}`, {
                headers: { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
            })

            if (response.ok) {
                const data = await response.json()
                setPrintData(data.students || [])
                setStudents(data.students || [])
                setSelectedStudentIds(data.students?.map(s => s.id) || [])
                message.success(`成功获取 ${data.total} 名学生的打印数据`)
            } else {
                const error = await response.json()
                console.error('打印数据API错误:', error)
                // 安全处理错误信息显示
                let errorMessage = '获取打印数据失败'
                if (error.detail) {
                    if (typeof error.detail === 'string') {
                        errorMessage = error.detail
                    } else if (Array.isArray(error.detail)) {
                        // FastAPI 验证错误通常是数组
                        errorMessage = error.detail.map(e => `${e.loc.join('.')}: ${e.msg}`).join('; ')
                    } else {
                        errorMessage = JSON.stringify(error.detail)
                    }
                }
                message.error(errorMessage)
            }
        } catch (error) {
            message.error('获取打印数据失败')
        } finally {
            setLoading(false)
        }
    }

    React.useEffect(() => {
        if (academicYear || gradeCode) {
            fetchClasses()
        }
    }, [academicYear, gradeCode])

    // 在新窗口中打开打印预览
    const handlePrint = () => {
        if (printData.length === 0) {
            message.warning('请先加载数据')
            return
        }

        const selectedStudents = printData.filter(s => selectedStudentIds.includes(s.id))
        if (selectedStudents.length === 0) {
            message.warning('请选择要打印的学生')
            return
        }

        // 获取打印内容的HTML
        const printContent = printRef.current
        if (!printContent) {
            message.error('打印内容未找到')
            return
        }

        // 获取当前页面的CSS样式
        const styles = Array.from(document.querySelectorAll('link[rel="stylesheet"], style'))
            .map(el => el.outerHTML)
            .join('\n')

        // 构建新窗口的HTML
        const printWindowContent = `
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>成绩登记卡打印预览 - 共${selectedStudents.length}人</title>
    ${styles}
    <style>
        body {
            margin: 0;
            padding: 0;
            background: #f5f5f5;
        }
        .print-control-bar {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            z-index: 1000;
        }
        .print-control-bar .info {
            font-size: 16px;
        }
        .print-control-bar button {
            padding: 8px 20px;
            margin-left: 12px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
        }
        .print-control-bar .btn-print {
            background: white;
            color: #667eea;
        }
        .print-control-bar .btn-print:hover {
            background: #f0f0f0;
        }
        .print-control-bar .btn-close {
            background: rgba(255,255,255,0.2);
            color: white;
        }
        .print-control-bar .btn-close:hover {
            background: rgba(255,255,255,0.3);
        }
        .print-body {
            padding-top: 70px;
            padding-bottom: 20px;
        }
        /* 预览时：卡片紧凑排列 */
        .print-card-wrapper {
            margin-bottom: 10px;
        }
        .print-card-wrapper:last-child {
            margin-bottom: 0;
        }
        .score-card-print {
            margin: 0 auto;
            min-height: auto !important;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            border: 1px solid #ddd;
        }
        .score-card-print.landscape {
            min-height: auto !important;
        }
        /* 打印时：自动分页 */
        @media print {
            .print-control-bar {
                display: none !important;
            }
            .print-body {
                padding-top: 0;
            }
            body {
                background: white;
                margin: 0;
                padding: 0;
            }
            .print-card-wrapper {
                page-break-after: always;
                margin-bottom: 0;
            }
            .print-card-wrapper:last-child {
                page-break-after: auto;
            }
            .score-card-print {
                box-shadow: none;
                border: none;
            }
        }
    </style>
</head>
<body>
    <div class="print-control-bar">
        <span class="info">📋 成绩登记卡预览 - 共 <strong>${selectedStudents.length}</strong> 名学生</span>
        <div>
            <button class="btn-print" onclick="window.print()">🖨️ 打印 / 保存为PDF</button>
            <button class="btn-close" onclick="window.close()">✕ 关闭</button>
        </div>
    </div>
    <div class="print-body">
        ${printContent.innerHTML}
    </div>
</body>
</html>`

        // 打开新窗口
        const printWindow = window.open('', '_blank', 'width=1024,height=768')
        if (printWindow) {
            printWindow.document.write(printWindowContent)
            printWindow.document.close()
        } else {
            message.error('无法打开打印窗口，请检查浏览器弹窗设置')
        }
    }

    // 打印免测申请表
    const handlePrintExemption = () => {
        // 获取选中的学生（可以为空）
        const selectedStudents = printData.filter(s => selectedStudentIds.includes(s.id))

        // 如果没有选择学生，创建一个空白模板
        const studentsToRender = selectedStudents.length > 0
            ? selectedStudents
            : [{ id: 'blank', name: '', gender: '', student_code: '', class_name: '', ethnicity: '', birthday: '' }]

        // 获取当前页面的CSS样式
        const styles = Array.from(document.querySelectorAll('link[rel="stylesheet"], style'))
            .map(el => el.outerHTML)
            .join('\n')

        // 渲染免测申请表内容
        const exemptionContent = studentsToRender.map(student => `
            <div class="print-card-wrapper">
                <div class="score-card-print" style="width: 210mm; padding: 10mm 15mm; margin: 0 auto; box-sizing: border-box;">
                    <div class="score-card-container">
                        <div class="card-header" style="margin-bottom: 15px;">
                            <h2 class="card-title" style="text-align: center; font-size: 18pt; font-weight: bold;">免予执行《国家学生体质健康标准》申请表</h2>
                        </div>
                        <table class="score-table exemption-table" style="width: 100%; border-collapse: collapse; border: 1px solid #000; font-size: 22pt; font-weight: bold;">
                            <colgroup>
                                <col style="width: 8.33%" />
                                <col style="width: 8.33%" />
                                <col style="width: 8.33%" />
                                <col style="width: 8.33%" />
                                <col style="width: 8.33%" />
                                <col style="width: 8.33%" />
                                <col style="width: 6%" />
                                <col style="width: 6%" />
                                <col style="width: 8.33%" />
                                <col style="width: 8.33%" />
                                <col style="width: 10.5%" />
                                <col style="width: 10.5%" />
                            </colgroup>
                            <tbody>
                                <tr>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">姓　　名</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">${student.name || ''}</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">性　　别</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">${student.gender || ''}</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">学　　号</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">${student.education_id || ''}</td>
                                </tr>
                                <tr>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center; line-height: 1.4;">班　　级<br/>/院(系)</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">${student.class_name || ''}</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">民　　族</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">${student.ethnicity || ''}</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">出生日期</td>
                                    <td colspan="2" style="border: 1px solid #000; padding: 8px; text-align: center;">${student.birthday || ''}</td>
                                </tr>
                                <tr>
                                    <td colspan="2" style="border: 1px solid #000; padding: 10px; text-align: center; vertical-align: middle;">原因</td>
                                    <td colspan="10" style="border: 1px solid #000; padding: 15px; vertical-align: top; height: 420px; position: relative;">
                                        <div style="min-height: 160px;"></div>
                                        <div style="position: absolute; bottom: 15px; right: 20px; text-align: left; font-weight: normal;">
                                            <div style="margin-bottom: 30px; padding-left: 0;">申请人：</div>
                                            <div style="letter-spacing: 1.5em; padding-left: 2em;">年 月 日</div>
                                        </div>
                                    </td>
                                </tr>
                                <tr>
                                    <td colspan="3" style="border: 1px solid #000; padding: 10px; height: 40px; text-align: center; vertical-align: middle;">体育教师签字</td>
                                    <td colspan="3" style="border: 1px solid #000; padding: 10px; height: 40px; vertical-align: middle;"></td>
                                    <td colspan="3" style="border: 1px solid #000; padding: 10px; height: 40px; text-align: center; vertical-align: middle;">家长签字</td>
                                    <td colspan="3" style="border: 1px solid #000; padding: 10px; height: 40px; vertical-align: middle;"></td>
                                </tr>
                                <tr>
                                    <td colspan="2" style="border: 1px solid #000; padding: 10px; text-align: center; vertical-align: middle; writing-mode: vertical-rl; text-orientation: upright; letter-spacing: 3px;">学校体育部门意见</td>
                                    <td colspan="10" style="border: 1px solid #000; padding: 15px; vertical-align: top; height: 370px; position: relative;">
                                        <div style="min-height: 120px;"></div>
                                        <div style="position: absolute; bottom: 15px; right: 20px; text-align: left; font-weight: normal;">
                                            <div style="margin-bottom: 30px; padding-left: 0;">学校签章：</div>
                                            <div style="letter-spacing: 1.5em; padding-left: 3em;">年 月 日</div>
                                        </div>
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                        <div style="margin-top: 10px; font-size: 14pt; color: #333; text-indent: 1em;">注：中等职业学校及普通高等学校的学生，"家长签字"由学生本人签字。</div>
                    </div>
                </div>
            </div>`).join('')

        const titleText = selectedStudents.length > 0
            ? `免测申请表预览 - 共${selectedStudents.length}人`
            : '免测申请表（空白）预览'

        const printWindowContent = `
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>${titleText}</title>
    ${styles}
    <style>
        body { margin: 0; padding: 0; background: #f5f5f5; }
        .print-control-bar {
            position: fixed; top: 0; left: 0; right: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; padding: 12px 24px;
            display: flex; justify-content: space-between; align-items: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15); z-index: 1000;
        }
        .print-control-bar .info { font-size: 16px; }
        .print-control-bar button {
            padding: 8px 20px; margin-left: 12px; border: none;
            border-radius: 4px; cursor: pointer; font-size: 14px; font-weight: 500;
        }
        .print-control-bar .btn-print { background: white; color: #667eea; }
        .print-control-bar .btn-close { background: rgba(255,255,255,0.2); color: white; }
        .print-body { padding-top: 70px; padding-bottom: 20px; }
        .print-card-wrapper { margin-bottom: 10px; }
        .score-card-print { margin: 0 auto; min-height: auto !important; box-shadow: 0 1px 3px rgba(0,0,0,0.1); border: 1px solid #ddd; }
        @media print {
            .print-control-bar { display: none !important; }
            .print-body { padding-top: 0; }
            body { background: white; margin: 0; padding: 0; }
            .print-card-wrapper { page-break-after: always; margin-bottom: 0; }
            .print-card-wrapper:last-child { page-break-after: auto; }
            .score-card-print { box-shadow: none; border: none; }
        }
    </style>
</head>
<body>
    <div class="print-control-bar">
        <span class="info">📋 ${titleText}</span>
        <div>
            <button class="btn-print" onclick="window.print()">🖨️ 打印 / 保存为PDF</button>
            <button class="btn-close" onclick="window.close()">✕ 关闭</button>
        </div>
    </div>
    <div class="print-body">
        ${exemptionContent}
    </div>
</body>
</html>`

        const printWindow = window.open('', '_blank', 'width=1024,height=768')
        if (printWindow) {
            printWindow.document.write(printWindowContent)
            printWindow.document.close()
        } else {
            message.error('无法打开打印窗口，请检查浏览器弹窗设置')
        }
    }

    const handleSelectAll = () => {
        if (selectedStudentIds.length === students.length) {
            setSelectedStudentIds([])
        } else {
            setSelectedStudentIds(students.map(s => s.id))
        }
    }

    // 获取年级名称
    const getGradeName = (code) => {
        const grade = gradeOptions.find(g => g.code === code)
        return grade ? grade.name : code
    }

    // 获取班级名称
    const getClassName = (id) => {
        const cls = classes.find(c => c.id === id)
        return cls ? cls.class_name : ''
    }



    const getTemplateComponent = (student, schoolInfo) => {
        const templateType = student.template_type || 'primary12'
        const props = {
            student,
            schoolInfo,
            showClassTeacher,
            showSportsTeacher,
            showQRCode
        }

        switch (templateType) {
            case 'primary12': return <Primary12Template {...props} />
            case 'primary34': return <Primary34Template {...props} />
            case 'primary56': return <Primary56Template {...props} />
            case 'middle': return <MiddleSchoolTemplate {...props} />
            case 'high': return <HighSchoolTemplate {...props} />
            case 'university': return <UniversityTemplate {...props} />
            default: return <Primary12Template {...props} />
        }
    }

    // schoolInfo 已从 API 获取，见 useEffect

    return (
        <div style={{ padding: 24 }}>
            <Card
                title={
                    <Space>
                        <PrinterOutlined style={{ fontSize: 24, color: '#1890ff' }} />
                        <Title level={4} style={{ margin: 0 }}>成绩登记卡打印</Title>
                    </Space>
                }
            >
                <Row gutter={16} style={{ marginBottom: 16 }}>
                    <Col span={4}>
                        <Form.Item label="学年" style={{ marginBottom: 8 }}>
                            <Select value={academicYear} onChange={setAcademicYear} placeholder="选择学年" allowClear style={{ width: '100%' }}>
                                {academicYears.map(year => <Option key={year} value={year}>{year}</Option>)}
                            </Select>
                        </Form.Item>
                    </Col>
                    <Col span={4}>
                        <Form.Item label="年级" style={{ marginBottom: 8 }}>
                            <Select value={gradeCode} onChange={(v) => { setGradeCode(v); setClassId(null) }} placeholder="选择年级" allowClear style={{ width: '100%' }}>
                                {gradeOptions.map(g => <Option key={g.code} value={g.code}>{g.name}</Option>)}
                            </Select>
                        </Form.Item>
                    </Col>
                    <Col span={5}>
                        <Form.Item label="班级" style={{ marginBottom: 8 }}>
                            <Select value={classId} onChange={setClassId} placeholder="选择班级" allowClear style={{ width: '100%' }}>
                                {classes.map(c => <Option key={c.id} value={c.id}>{c.class_name}</Option>)}
                            </Select>
                        </Form.Item>
                    </Col>
                    <Col span={11}>
                        <Form.Item label=" " colon={false} style={{ marginBottom: 8 }}>
                            <Space>
                                <Button type="primary" onClick={fetchPrintData} loading={loading}>加载数据</Button>
                                <Button type="primary" icon={<PrinterOutlined />} onClick={handlePrint} disabled={printData.length === 0}>
                                    打印({selectedStudentIds.length})
                                </Button>
                                <Button icon={<PrinterOutlined />} onClick={handlePrintExemption}>
                                    免测申请表{selectedStudentIds.length > 0 ? `(${selectedStudentIds.length})` : '(空白)'}
                                </Button>

                            </Space>
                        </Form.Item>
                    </Col>
                </Row>
                <Row gutter={16} style={{ marginBottom: 16 }}>
                    <Col span={24}>
                        <Space size="large">
                            <span style={{ color: '#666' }}>签名设置：</span>
                            <Space>
                                <Switch checked={showClassTeacher} onChange={setShowClassTeacher} size="small" />
                                <span>班主任签名</span>
                            </Space>
                            <Space>
                                <Switch checked={showSportsTeacher} onChange={setShowSportsTeacher} size="small" />
                                <span>体育老师签名</span>
                            </Space>
                            <Space>
                                <Switch checked={showQRCode} onChange={setShowQRCode} size="small" />
                                <span>显示二维码</span>
                            </Space>
                        </Space>
                    </Col>
                </Row>

                {students.length > 0 && (
                    <>
                        <Divider orientation="left">学生列表 (共{students.length}人，已选{selectedStudentIds.length}人)</Divider>
                        <div style={{ maxHeight: 250, overflow: 'auto', marginBottom: 16 }}>
                            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
                                <thead>
                                    <tr style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', width: 40 }}>
                                            <input type="checkbox" checked={selectedStudentIds.length === students.length} onChange={handleSelectAll} />
                                        </th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center' }}>姓名</th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center' }}>学号</th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center', width: 50 }}>性别</th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center' }}>班级</th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center', width: 80 }}>模版</th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center', width: 60 }}>总分</th>
                                        <th style={{ padding: '10px 6px', border: '1px solid #5a67d8', textAlign: 'center', width: 70 }}>等级</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {students.map(s => {
                                        const testData = Object.values(s.tests || {})[0] || {}
                                        // 模版名称映射
                                        const templateNameMap = {
                                            'primary12': '小学1-2年级',
                                            'primary34': '小学3-4年级',
                                            'primary56': '小学5-6年级',
                                            'middle': '初中',
                                            'high': '高中',
                                            'university': '大学'
                                        }
                                        // 等级颜色映射
                                        const gradeColorMap = {
                                            'A': { text: '优秀', color: '#52c41a', bg: '#f6ffed' },
                                            'B': { text: '良好', color: '#1890ff', bg: '#e6f7ff' },
                                            'C': { text: '及格', color: '#faad14', bg: '#fffbe6' },
                                            'D': { text: '不及格', color: '#ff4d4f', bg: '#fff2f0' }
                                        }
                                        const gradeInfo = gradeColorMap[testData.grade] || { text: testData.grade || '-', color: '#999', bg: 'transparent' }
                                        return (
                                            <tr key={s.id} style={{ background: selectedStudentIds.includes(s.id) ? '#e6f7ff' : 'white' }}>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center' }}>
                                                    <input type="checkbox" checked={selectedStudentIds.includes(s.id)}
                                                        onChange={(e) => {
                                                            if (e.target.checked) setSelectedStudentIds([...selectedStudentIds, s.id])
                                                            else setSelectedStudentIds(selectedStudentIds.filter(id => id !== s.id))
                                                        }} />
                                                </td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center', fontWeight: 500 }}>{s.name}</td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center', fontFamily: 'monospace', fontSize: 12 }}>{s.student_no}</td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center' }}>{s.gender}</td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center' }}>{s.class_name}</td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center', fontSize: 11, color: '#666' }}>{templateNameMap[s.template_type] || s.template_type}</td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center', fontWeight: 600 }}>{testData.composite_score || '-'}</td>
                                                <td style={{ padding: '8px 6px', border: '1px solid #e8e8e8', textAlign: 'center', color: gradeInfo.color, background: gradeInfo.bg, fontWeight: 500 }}>{gradeInfo.text}</td>
                                            </tr>
                                        )
                                    })}
                                </tbody>
                            </table>
                        </div>
                    </>
                )}

                <Divider>打印预览</Divider>

                <div className="print-preview">
                    <div ref={printRef} className="print-container">
                        {printData.length > 0 ? (
                            printData.filter(s => selectedStudentIds.includes(s.id)).map(student => (
                                <div key={student.id} className="print-card-wrapper">
                                    {getTemplateComponent(student, schoolInfo)}
                                </div>
                            ))
                        ) : (
                            <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>
                                请选择学年、年级、班级后点击"加载数据"
                            </div>
                        )}
                    </div>
                </div>
            </Card>


        </div>
    )
}

export default ScoreReportCard

