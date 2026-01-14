import React, { useState, useEffect } from 'react';
import { Input, Tag, Typography, Empty, Spin, Space, Flex } from 'antd';
import { SearchOutlined } from '@ant-design/icons';
import { classAPI } from '../../services/api';

const { Search } = Input;
const { Text } = Typography;

/**
 * 班级编码搜索组件
 * 支持根据关键词搜索班级编码
 */
const ClassCodeSearch = ({ 
  onSelect, 
  placeholder = "搜索班级编码或名称...",
  showResults = true,
  maxResults = 10 
}) => {
  const [keyword, setKeyword] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  // 搜索班级编码
  const searchClassCodes = async (searchKeyword) => {
    if (!searchKeyword.trim()) {
      setResults([]);
      setSearched(false);
      return;
    }

    setLoading(true);
    try {
      const response = await classAPI.searchClassCodes(searchKeyword, maxResults);
      setResults(response.results || []);
      setSearched(true);
    } catch (error) {
      console.error('搜索班级编码失败:', error);
      setResults([]);
      setSearched(true);
    } finally {
      setLoading(false);
    }
  };

  // 处理搜索
  const handleSearch = (value) => {
    setKeyword(value);
    searchClassCodes(value);
  };

  // 处理选择
  const handleSelect = (item) => {
    if (onSelect) {
      onSelect(item);
    }
  };

  // 防抖搜索
  useEffect(() => {
    const timer = setTimeout(() => {
      if (keyword) {
        searchClassCodes(keyword);
      }
    }, 300);

    return () => clearTimeout(timer);
  }, [keyword]);

  // 渲染搜索结果项
  const renderResultItem = (item) => (
    <div
      key={item.code}
      onClick={() => handleSelect(item)}
      style={{ 
        cursor: 'pointer',
        padding: '12px 16px',
        borderRadius: '6px',
        margin: '4px 0',
        borderBottom: '1px solid #f0f0f0'
      }}
      className="class-code-search-item"
    >
      <div>
        <Space>
          <Tag color="blue" style={{ fontFamily: 'monospace', fontSize: '14px' }}>
            {item.code}
          </Tag>
          <Text strong>{item.full_name}</Text>
        </Space>
      </div>
      <div style={{ marginTop: 4 }}>
        <Space size="small">
          <Tag size="small">{item.campus_name}</Tag>
          <Tag size="small">{item.grade_name}</Tag>
          <Tag size="small">{item.class_name}</Tag>
        </Space>
      </div>
    </div>
  );

  return (
    <div className="class-code-search">
      <Search
        placeholder={placeholder}
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        onSearch={handleSearch}
        enterButton={<SearchOutlined />}
        size="large"
        allowClear
      />

      {showResults && (
        <div style={{ marginTop: 16 }}>
          {loading && (
            <div style={{ textAlign: 'center', padding: '20px' }}>
              <Spin size="small" />
              <Text type="secondary" style={{ marginLeft: 8 }}>搜索中...</Text>
            </div>
          )}

          {!loading && searched && (results.items?.length || 0) === 0 && (
            <Empty
              image={Empty.PRESENTED_IMAGE_SIMPLE}
              description="未找到匹配的班级编码"
              style={{ padding: '20px' }}
            />
          )}

          {!loading && results.items?.length || 0 > 0 && (
            <div>
              <div style={{ marginBottom: 8 }}>
                <Text type="secondary">
                  找到 {results.items?.length || 0} 个匹配结果
                </Text>
              </div>
              
              <Flex
                vertical
                style={{
                  background: '#fff',
                  border: '1px solid #d9d9d9',
                  borderRadius: '6px',
                  maxHeight: '300px',
                  overflow: 'auto'
                }}
              >
                {results.map(renderResultItem)}
              </Flex>
            </div>
          )}
        </div>
      )}

      <style jsx>{`
        .class-code-search-item:hover {
          background-color: #f5f5f5;
        }
      `}</style>
    </div>
  );
};

export default ClassCodeSearch;