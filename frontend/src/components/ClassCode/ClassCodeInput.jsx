import React, { useState, useEffect } from 'react';
import { Input, Select, Button, Space, Typography, Alert, Tooltip, Tag } from 'antd';
import { InfoCircleOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';
import { classAPI } from '../../services/api';

const { Text } = Typography;
const { Option } = Select;

/**
 * 班级编码输入组件
 * 支持手动输入编码或通过选择器生成编码
 */
const ClassCodeInput = ({ 
  value, 
  onChange, 
  disabled = false, 
  placeholder = "请输入5位班级编码",
  showGenerator = true,
  showValidator = true 
}) => {
  const [inputValue, setInputValue] = useState(value || '');
  const [validation, setValidation] = useState({ isValid: null, info: null, error: null });
  const [isValidating, setIsValidating] = useState(false);
  
  // 生成器状态
  const [campusId, setCampusId] = useState(1);
  const [gradeCode, setGradeCode] = useState("11");
  const [classNumber, setClassNumber] = useState(1);
  const [generatedInfo, setGeneratedInfo] = useState(null);

  // 校区选项
  const campusOptions = [
    { value: 1, label: '主校区' },
    { value: 2, label: '分校区' }
  ];

  // 年级选项 - 根据国家标准
  const gradeOptions = [
    { value: "11", label: "小学一年级", stage: "小学" },
    { value: "12", label: "小学二年级", stage: "小学" },
    { value: "13", label: "小学三年级", stage: "小学" },
    { value: "14", label: "小学四年级", stage: "小学" },
    { value: "15", label: "小学五年级", stage: "小学" },
    { value: "16", label: "小学六年级", stage: "小学" },
    { value: "21", label: "初中一年级", stage: "初中" },
    { value: "22", label: "初中二年级", stage: "初中" },
    { value: "23", label: "初中三年级", stage: "初中" },
    { value: "31", label: "高中一年级", stage: "高中" },
    { value: "32", label: "高中二年级", stage: "高中" },
    { value: "33", label: "高中三年级", stage: "高中" },
    { value: "41", label: "大学一年级", stage: "大学" },
    { value: "42", label: "大学二年级", stage: "大学" },
    { value: "43", label: "大学三年级", stage: "大学" },
    { value: "44", label: "大学四年级", stage: "大学" }
  ];

  // 班级选项
  const classOptions = Array.from({ length: 9 }, (_, i) => ({
    value: i + 1,
    label: `${i + 1}班`
  }));

  // 验证班级编码
  const validateCode = async (code) => {
    if (!code || code.length !== 5) {
      setValidation({ isValid: false, info: null, error: '编码必须是5位数字' });
      return;
    }

    if (!/^\d{5}$/.test(code)) {
      setValidation({ isValid: false, info: null, error: '编码只能包含数字' });
      return;
    }

    setIsValidating(true);
    try {
      const response = await classAPI.validateClassCode(code);
      
      if (response.is_valid) {
        setValidation({ 
          isValid: true, 
          info: response.info, 
          error: null 
        });
      } else {
        setValidation({ 
          isValid: false, 
          info: null, 
          error: '编码格式不正确' 
        });
      }
    } catch (error) {
      setValidation({ 
        isValid: false, 
        info: null, 
        error: '验证失败，请检查网络连接' 
      });
    } finally {
      setIsValidating(false);
    }
  };

  // 生成班级编码
  const generateCode = async () => {
    try {
      const response = await classAPI.generateClassCode(gradeCode, campusId, classNumber);
      const newCode = response.code;
      
      setInputValue(newCode);
      setGeneratedInfo(response.info);
      
      // 触发onChange
      if (onChange) {
        onChange(newCode);
      }
      
      // 验证生成的编码
      await validateCode(newCode);
    } catch (error) {
      console.error('生成班级编码失败:', error);
    }
  };

  // 处理输入变化
  const handleInputChange = (e) => {
    const newValue = e.target.value;
    setInputValue(newValue);
    
    if (onChange) {
      onChange(newValue);
    }
    
    // 重置验证状态
    setValidation({ isValid: null, info: null, error: null });
    
    // 延迟验证
    if (newValue && newValue.length === 5) {
      setTimeout(() => validateCode(newValue), 300);
    }
  };

  // 同步外部value
  useEffect(() => {
    if (value !== inputValue) {
      setInputValue(value || '');
      if (value && value.length === 5) {
        validateCode(value);
      }
    }
  }, [value]);

  // 获取输入框状态
  const getInputStatus = () => {
    if (isValidating) return '';
    if (validation.isValid === true) return 'success';
    if (validation.isValid === false) return 'error';
    return '';
  };

  // 获取输入框后缀图标
  const getSuffixIcon = () => {
    if (isValidating) return <InfoCircleOutlined spin />;
    if (validation.isValid === true) return <CheckCircleOutlined style={{ color: '#52c41a' }} />;
    if (validation.isValid === false) return <CloseCircleOutlined style={{ color: '#ff4d4f' }} />;
    return null;
  };

  return (
    <div className="class-code-input">
      <Space direction="vertical" style={{ width: '100%' }}>
        {/* 主输入框 */}
        <div>
          <Input
            value={inputValue}
            onChange={handleInputChange}
            placeholder={placeholder}
            disabled={disabled}
            status={getInputStatus()}
            suffix={getSuffixIcon()}
            maxLength={5}
            style={{ fontFamily: 'monospace', fontSize: '16px' }}
          />
          
          {/* 验证信息 */}
          {showValidator && validation.error && (
            <Alert
              message={validation.error}
              type="error"
              size="small"
              style={{ marginTop: 4 }}
            />
          )}
          
          {showValidator && validation.info && (
            <div style={{ marginTop: 4 }}>
              <Tag color="success">{validation.info.full_name}</Tag>
              <Text type="secondary" style={{ fontSize: '12px' }}>
                {validation.info.campus_name} · {validation.info.grade_name} · {validation.info.class_name}
              </Text>
            </div>
          )}
        </div>

        {/* 编码生成器 */}
        {showGenerator && (
          <div style={{ 
            padding: '12px', 
            background: '#fafafa', 
            borderRadius: '6px',
            border: '1px solid #d9d9d9'
          }}>
            <div style={{ marginBottom: 8 }}>
              <Text strong>编码生成器</Text>
              <Tooltip title="根据校区、年级、班级自动生成编码">
                <InfoCircleOutlined style={{ marginLeft: 4, color: '#999' }} />
              </Tooltip>
            </div>
            
            <Space wrap>
              <Select
                value={campusId}
                onChange={setCampusId}
                style={{ width: 100 }}
                size="small"
              >
                {campusOptions.map(option => (
                  <Option key={option.value} value={option.value}>
                    {option.label}
                  </Option>
                ))}
              </Select>
              
              <Select
                value={gradeCode}
                onChange={setGradeCode}
                style={{ width: 120 }}
                size="small"
              >
                {gradeOptions.map(option => (
                  <Option key={option.value} value={option.value}>
                    {option.label}
                  </Option>
                ))}
              </Select>
              
              <Select
                value={classNumber}
                onChange={setClassNumber}
                style={{ width: 80 }}
                size="small"
              >
                {classOptions.map(option => (
                  <Option key={option.value} value={option.value}>
                    {option.label}
                  </Option>
                ))}
              </Select>
              
              <Button 
                type="primary" 
                size="small" 
                onClick={generateCode}
                disabled={disabled}
              >
                生成编码
              </Button>
            </Space>
            
            {generatedInfo && (
              <div style={{ marginTop: 8 }}>
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  将生成: {generatedInfo.full_name}
                </Text>
              </div>
            )}
          </div>
        )}

        {/* 编码规则说明 */}
        <div style={{ fontSize: '12px', color: '#999' }}>
          <Text type="secondary">
            编码规则: AABCD (AA=年级编码, B=分隔符0, C=校区, D=班级)
          </Text>
          <br />
          <Text type="secondary">
            示例: 11011 = 小学一年级主校区1班
          </Text>
        </div>
      </Space>
    </div>
  );
};

export default ClassCodeInput;