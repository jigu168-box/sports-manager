// 班级编辑表单优化版本 - 仅包含表单部分
// 这是一个参考文件，展示优化后的表单布局

{/* 优化后的班级编辑表单 */}
<Form
  form={form}
  layout="vertical"
  onFinish={handleSubmit}
  initialValues={{
    status: 'active',
    max_students: 50
  }}
>
  {/* 模式切换提示 */}
  {modalType === 'create' && (
    <Alert
      message={autoGenerateCode ? "自动生成模式" : "手动输入模式"}
      description={autoGenerateCode ? 
        "系统将根据您的选择自动生成班级编码和名称" : 
        "请手动输入班级编码和名称"
      }
      type={autoGenerateCode ? "info" : "warning"}
      showIcon
      style={{ marginBottom: 16 }}
    />
  )}

  {/* 自动生成模式的表单 */}
  {modalType === 'create' && autoGenerateCode ? (
    <>
      <Row gutter={16}>
        <Col span={8}>
          <Form.Item
            name="grade"
            label="年级"
            rules={[{ required: true, message: '请选择年级' }]}
          >
            <Select placeholder="请选择年级">
              <Option value="1">一年级</Option>
              <Option value="2">二年级</Option>
              <Option value="3">三年级</Option>
              <Option value="4">四年级</Option>
              <Option value="5">五年级</Option>
              <Option value="6">六年级</Option>
              <Option value="7">初一</Option>
              <Option value="8">初二</Option>
              <Option value="9">初三</Option>
              <Option value="10">高一</Option>
              <Option value="11">高二</Option>
              <Option value="12">高三</Option>
            </Select>
          </Form.Item>
        </Col>
        
        <Col span={8}>
          <Form.Item
            name="schoolType"
            label="校区类型"
            rules={[{ required: true, message: '请选择校区类型' }]}
          >
            <Select placeholder="请选择校区">
              <Option value="1">主校区</Option>
              <Option value="2">分校区</Option>
              <Option value="3">实验校区</Option>
            </Select>
          </Form.Item>
        </Col>
        
        <Col span={8}>
          <Form.Item
            name="classNumber"
            label="班级序号"
            rules={[{ required: true, message: '请输入班级序号' }]}
          >
            <InputNumber 
              placeholder="如: 1"
              min={1} 
              max={9} 
              style={{ width: '100%' }}
            />
          </Form.Item>
        </Col>
      </Row>
      
      <Row gutter={16}>
        <Col span={24}>
          <Form.Item label="预览编码">
            <Input
              value={(() => {
                const grade = form.getFieldValue('grade')
                const schoolType = form.getFieldValue('schoolType')
                const classNumber = form.getFieldValue('classNumber')
                if (grade && schoolType && classNumber) {
                  const code = generateClassCode(grade, schoolType, classNumber)
                  return `${code} (${parseClassCode(code)})`
                }
                return '请先选择年级、校区和班级号'
              })()}
              disabled
              style={{ color: '#1890ff', fontWeight: 'bold' }}
            />
          </Form.Item>
        </Col>
      </Row>
    </>
  ) : (
    /* 手动输入模式的表单 */
    <Row gutter={16}>
      <Col span={12}>
        <Form.Item
          name="class_code"
          label="班级编码"
          rules={[
            { required: true, message: '请输入班级编码' },
            { pattern: /^\d{5}$/, message: '班级编码必须是5位数字' }
          ]}
        >
          <Input placeholder="如: 11011" />
        </Form.Item>
      </Col>
      
      <Col span={12}>
        <Form.Item
          name="class_name"
          label="班级名称"
          rules={[
            { required: true, message: '请输入班级名称' },
            { max: 100, message: '班级名称最多100个字符' }
          ]}
        >
          <Input placeholder="如: 一年级主校区1班" />
        </Form.Item>
      </Col>
    </Row>
  )}

  {/* 基本信息区域 */}
  <div style={{ 
    background: '#fafafa', 
    padding: '16px', 
    borderRadius: '6px', 
    marginBottom: '16px',
    border: '1px solid #f0f0f0'
  }}>
    <h4 style={{ 
      margin: '0 0 16px 0', 
      color: '#1890ff',
      fontSize: '14px',
      fontWeight: 'bold'
    }}>
      📚 基本信息
    </h4>
    
    <Row gutter={16}>
      <Col span={12}>
        <Form.Item
          name="grade"
          label="年级"
          rules={[{ required: true, message: '请选择年级' }]}
        >
          <Select placeholder="请选择年级" disabled={modalType === 'create' && autoGenerateCode}>
            <Option value="1">一年级</Option>
            <Option value="2">二年级</Option>
            <Option value="3">三年级</Option>
            <Option value="4">四年级</Option>
            <Option value="5">五年级</Option>
            <Option value="6">六年级</Option>
            <Option value="7">初一</Option>
            <Option value="8">初二</Option>
            <Option value="9">初三</Option>
            <Option value="10">高一</Option>
            <Option value="11">高二</Option>
            <Option value="12">高三</Option>
          </Select>
        </Form.Item>
      </Col>
      
      <Col span={12}>
        <Form.Item label="学年">
          <Input 
            value={getCurrentAcademicYear()} 
            disabled 
            style={{ 
              backgroundColor: '#f5f5f5',
              color: '#1890ff',
              fontWeight: 'bold'
            }}
          />
          <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
            学年由系统统一管理，如需修改请联系管理员
          </div>
        </Form.Item>
      </Col>
    </Row>

    <Row gutter={16}>
      <Col span={12}>
        <Form.Item
          name="status"
          label="状态"
          rules={[{ required: true, message: '请选择状态' }]}
        >
          <Select placeholder="请选择状态">
            <Option value="active">
              <Badge status="success" text="正常" />
            </Option>
            <Option value="inactive">
              <Badge status="default" text="停用" />
            </Option>
            <Option value="graduated">
              <Badge status="processing" text="已毕业" />
            </Option>
          </Select>
        </Form.Item>
      </Col>
      
      <Col span={12}>
        <Form.Item
          name="max_students"
          label="最大学生数"
        >
          <InputNumber 
            placeholder="如: 50"
            min={1}
            max={100}
            style={{ width: '100%' }}
            addonAfter="人"
          />
        </Form.Item>
      </Col>
    </Row>
  </div>

  {/* 师资配置区域 */}
  <div style={{ 
    background: '#f6ffed', 
    padding: '16px', 
    borderRadius: '6px', 
    marginBottom: '16px',
    border: '1px solid #b7eb8f'
  }}>
    <h4 style={{ 
      margin: '0 0 16px 0', 
      color: '#52c41a',
      fontSize: '14px',
      fontWeight: 'bold'
    }}>
      👨‍🏫 师资配置
    </h4>
    
    <Row gutter={16}>
      <Col span={8}>
        <Form.Item
          name="class_teacher_name"
          label="班主任"
        >
          <Input 
            placeholder="请输入班主任姓名" 
            prefix={<UserOutlined style={{ color: '#1890ff' }} />}
          />
        </Form.Item>
      </Col>
      
      <Col span={8}>
        <Form.Item
          name="assistant_teacher_name"
          label="副班主任"
        >
          <Input 
            placeholder="请输入副班主任姓名" 
            prefix={<UserOutlined style={{ color: '#52c41a' }} />}
          />
        </Form.Item>
      </Col>
      
      <Col span={8}>
        <Form.Item
          name="sports_teacher_name"
          label="体育教师"
        >
          <Input 
            placeholder="请输入体育教师姓名" 
            prefix={<UserOutlined style={{ color: '#fa8c16' }} />}
          />
        </Form.Item>
      </Col>
    </Row>
  </div>

  {/* 场地设施区域 */}
  <div style={{ 
    background: '#fff7e6', 
    padding: '16px', 
    borderRadius: '6px', 
    marginBottom: '16px',
    border: '1px solid #ffd591'
  }}>
    <h4 style={{ 
      margin: '0 0 16px 0', 
      color: '#fa8c16',
      fontSize: '14px',
      fontWeight: 'bold'
    }}>
      🏫 场地设施
    </h4>
    
    <Row gutter={16}>
      <Col span={24}>
        <Form.Item
          name="classroom"
          label="教室位置"
        >
          <Input 
            placeholder="如: 教学楼A101、实验楼B201" 
            prefix={<BookOutlined style={{ color: '#fa8c16' }} />}
            suffix={
              <Tooltip title="请输入详细的教室位置信息，便于师生查找">
                <InfoCircleOutlined style={{ color: 'rgba(0,0,0,.45)' }} />
              </Tooltip>
            }
          />
        </Form.Item>
      </Col>
    </Row>
  </div>

  {/* 备注信息区域 */}
  <div style={{ 
    background: '#f0f5ff', 
    padding: '16px', 
    borderRadius: '6px', 
    marginBottom: '16px',
    border: '1px solid #adc6ff'
  }}>
    <h4 style={{ 
      margin: '0 0 16px 0', 
      color: '#1890ff',
      fontSize: '14px',
      fontWeight: 'bold'
    }}>
      📝 备注信息
    </h4>
    
    <Form.Item
      name="description"
      label="班级描述"
    >
      <TextArea 
        placeholder="请输入班级的特色、教学重点或其他重要信息"
        rows={3}
        showCount
        maxLength={500}
      />
    </Form.Item>
  </div>

  {/* 操作按钮 */}
  <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
    <Space>
      <Button onClick={() => setIsModalVisible(false)}>
        取消
      </Button>
      <Button type="primary" htmlType="submit" loading={classes.loading}>
        {modalType === 'create' ? '创建' : '更新'}
      </Button>
    </Space>
  </Form.Item>
</Form>