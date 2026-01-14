import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Row, 
  Col, 
  Statistic, 
  Table, 
  Button, 
  Space, 
  Modal, 
  Form, 
  Input, 
  Select, 
  message, 
  Typography, 
  Divider,
  Tag,
  Tooltip
} from 'antd';
import { 
  PlusOutlined, 
  SearchOutlined, 
  InfoCircleOutlined,
  EditOutlined,
  DeleteOutlined,
  DownloadOutlined
} from '@ant-design/icons';
import { classAPI } from '../services/api';
import ClassCodeInput from '../components/ClassCode/ClassCodeInput';
import ClassCodeSearch from '../components/ClassCode/ClassCodeSearch';

const { Title, Text } = Typography;
const { Option } = Select;

/**
 * 班级编码管理页面
 */
const ClassCodeManagement = () => {
  const [loading, setLoading] = useState(false);
  const [classes, setClasses] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [pagination, setPagination] = useState({
    current: 1,
    pageSize: 10,
    total: 0
  });
  
  // 搜索和过滤
  const [searchParams, setSearchParams] = useState({
    search: '',
    grade: null,
    campus_id: null,
    status: 'active'
  });

  // 模态框状态
  const [modalVisible, setModalVisible] = useState(false);
  const [editingClass, setEditingClass] = useState(null);
  const [form] = Form.useForm();

  // 加载班级列表
  const loadClasses = async (params = {}) => {
    setLoading(true);
    try {
      const response = await classAPI.getClasses({
        skip: (pagination.current - 1) * pagination.pageSize,
        limit: pagination.pageSize,
        ...searchParams,
        ...params
      });
      
      setClasses(response.items || []);
      setPagination(prev => ({
        ...prev,
        total: response.total || 0
      }));
    } catch (error) {
      message.error('加载班级列表失败');
      console.error('加载班级列表失败:', error);
    } finally {
      setLoading(false);
    }
  };

  // 加载统计信息
  const loadStatistics = async () => {
    try {
      const stats = await classAPI.getClassCodeStatistics();
      setStatistics(stats);
    } catch (error) {
      console.error('加载统计信息失败:', error);
    }
  };

  // 初始化数据
  useEffect(() => {
    loadClasses();
    loadStatistics();
  }, []);

  // 搜索参数变化时重新加载
  useEffect(() => {
    loadClasses();
  }, [searchParams, pagination.current, pagination.pageSize]);

  // 处理搜索
  const handleSearch = (value) => {
    setSearchParams(prev => ({ ...prev, search: value }));
    setPagination(prev => ({ ...prev, current: 1 }));
  };

  // 处理过滤
  const handleFilter = (key, value) => {
    setSearchParams(prev => ({ ...prev, [key]: value }));
    setPagination(prev => ({ ...prev, current: 1 }));
  };

  // 处理分页
  const handleTableChange = (paginationInfo) => {
    setPagination(prev => ({
      ...prev,
      current: paginationInfo.current,
      pageSize: paginationInfo.pageSize
    }));
  };

  // 打开创建/编辑模态框
  const openModal = (classData = null) => {
    setEditingClass(classData);
    setModalVisible(true);
    
    if (classData) {
      form.setFieldsValue(classData);
    } else {
      form.resetFields();
    }
  };

  // 关闭模态框
  const closeModal = () => {
    setModalVisible(false);
    setEditingClass(null);
    form.resetFields();
  };

  // 保存班级
  const handleSave = async (values) => {
    try {
      if (editingClass) {
        await classAPI.updateClass(editingClass.id, values);
        message.success('班级更新成功');
      } else {
        await classAPI.createClass(values);
        message.success('班级创建成功');
      }
      
      closeModal();
      loadClasses();
    } catch (error) {
      message.error(editingClass ? '更新班级失败' : '创建班级失败');
      console.error('保存班级失败:', error);
    }
  };

  // 删除班级
  const handleDelete = async (classId) => {
    Modal.confirm({
      title: '确认删除',
      content: '确定要删除这个班级吗？此操作不可恢复。',
      okText: '确定',
      cancelText: '取消',
      onOk: async () => {
        try {
          await classAPI.deleteClass(classId);
          message.success('班级删除成功');
          loadClasses();
        } catch (error) {
          message.error('删除班级失败');
          console.error('删除班级失败:', error);
        }
      }
    });
  };

  // 表格列定义
  const columns = [
    {
      title: '班级编码',
      dataIndex: 'class_code',
      key: 'class_code',
      width: 120,
      render: (code) => (
        <Tag color="blue" style={{ fontFamily: 'monospace', fontSize: '14px' }}>
          {code || '未设置'}
        </Tag>
      )
    },
    {
      title: '班级名称',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 150
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 100
    },
    {
      title: '学年',
      dataIndex: 'academic_year',
      key: 'academic_year',
      width: 120
    },
    {
      title: '班主任',
      dataIndex: 'class_teacher_name',
      key: 'class_teacher_name',
      width: 120
    },
    {
      title: '学生数',
      dataIndex: 'current_student_count',
      key: 'current_student_count',
      width: 80,
      render: (count, record) => `${count || 0}/${record.max_student_count || 60}`
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80,
      render: (status) => (
        <Tag color={status === 'active' ? 'green' : 'red'}>
          {status === 'active' ? '活跃' : '停用'}
        </Tag>
      )
    },
    {
      title: '操作',
      key: 'actions',
      width: 150,
      render: (_, record) => (
        <Space size="small">
          <Tooltip title="编辑">
            <Button 
              type="text" 
              icon={<EditOutlined />} 
              onClick={() => openModal(record)}
            />
          </Tooltip>
          <Tooltip title="删除">
            <Button 
              type="text" 
              danger 
              icon={<DeleteOutlined />} 
              onClick={() => handleDelete(record.id)}
            />
          </Tooltip>
        </Space>
      )
    }
  ];

  return (
    <div className="class-code-management">
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>班级编码管理</Title>
        <Text type="secondary">
          管理班级信息和编码，支持自动生成和手动设置班级编码
        </Text>
      </div>

      {/* 统计卡片 */}
      {statistics && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="总班级数"
                value={pagination.total}
                prefix={<InfoCircleOutlined />}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="主校区班级"
                value={statistics.by_campus?.[1]?.count || 0}
                styles={{ content: { color: "#3f8600" } }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="分校区班级"
                value={statistics.by_campus?.[2]?.count || 0}
                styles={{ content: { color: "#cf1322" } }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="可用编码"
                value={statistics.total_possible_codes || 0}
                suffix="个"
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* 搜索和过滤 */}
      <Card style={{ marginBottom: 24 }}>
        <Row gutter={16} align="middle">
          <Col span={8}>
            <Input.Search
              placeholder="搜索班级名称、编码或教师"
              value={searchParams.search}
              onChange={(e) => setSearchParams(prev => ({ ...prev, search: e.target.value }))}
              onSearch={handleSearch}
              allowClear
            />
          </Col>
          <Col span={4}>
            <Select
              placeholder="选择年级"
              value={searchParams.grade}
              onChange={(value) => handleFilter('grade', value)}
              allowClear
              style={{ width: '100%' }}
            >
              {Array.from({ length: 9 }, (_, i) => (
                <Option key={i + 1} value={`${i + 1}年级`}>
                  {i + 1}年级
                </Option>
              ))}
            </Select>
          </Col>
          <Col span={4}>
            <Select
              placeholder="选择校区"
              value={searchParams.campus_id}
              onChange={(value) => handleFilter('campus_id', value)}
              allowClear
              style={{ width: '100%' }}
            >
              <Option value={1}>主校区</Option>
              <Option value={2}>分校区</Option>
            </Select>
          </Col>
          <Col span={4}>
            <Select
              placeholder="选择状态"
              value={searchParams.status}
              onChange={(value) => handleFilter('status', value)}
              style={{ width: '100%' }}
            >
              <Option value="active">活跃</Option>
              <Option value="inactive">停用</Option>
            </Select>
          </Col>
          <Col span={4}>
            <Space>
              <Button 
                type="primary" 
                icon={<PlusOutlined />}
                onClick={() => openModal()}
              >
                新建班级
              </Button>
              <Button icon={<DownloadOutlined />}>
                导出
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 班级列表 */}
      <Card>
        <Table
          columns={columns}
          dataSource={classes}
          rowKey="id"
          loading={loading}
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) => 
              `第 ${range[0]}-${range[1]} 条，共 ${total} 条`
          }}
          onChange={handleTableChange}
        />
      </Card>

      {/* 创建/编辑模态框 */}
      <Modal
        title={editingClass ? '编辑班级' : '新建班级'}
        open={modalVisible}
        onCancel={closeModal}
        footer={null}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSave}
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="class_name"
                label="班级名称"
                rules={[{ required: true, message: '请输入班级名称' }]}
              >
                <Input placeholder="如：一年级1班" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="class_code"
                label="班级编码"
                rules={[
                  { pattern: /^\d{5}$/, message: '编码必须是5位数字' }
                ]}
              >
                <ClassCodeInput 
                  placeholder="自动生成或手动输入"
                  showGenerator={true}
                />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item
                name="grade"
                label="年级"
                rules={[{ required: true, message: '请选择年级' }]}
              >
                <Select placeholder="选择年级">
                  {Array.from({ length: 9 }, (_, i) => (
                    <Option key={i + 1} value={`${i + 1}年级`}>
                      {i + 1}年级
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="grade_level"
                label="年级级别"
                rules={[{ required: true, message: '请输入年级级别' }]}
              >
                <Select placeholder="选择级别">
                  {Array.from({ length: 9 }, (_, i) => (
                    <Option key={i + 1} value={i + 1}>
                      {i + 1}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="academic_year"
                label="学年"
                rules={[{ required: true, message: '请输入学年' }]}
              >
                <Input placeholder="如：2025-2026" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="class_teacher_name"
                label="班主任"
              >
                <Input placeholder="班主任姓名" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="assistant_teacher_name"
                label="副班主任"
              >
                <Input placeholder="副班主任姓名" />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item
            name="max_student_count"
            label="最大学生数"
            initialValue={60}
          >
            <Input type="number" min={1} max={100} />
          </Form.Item>

          <Divider />

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={closeModal}>
                取消
              </Button>
              <Button type="primary" htmlType="submit">
                {editingClass ? '更新' : '创建'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default ClassCodeManagement;