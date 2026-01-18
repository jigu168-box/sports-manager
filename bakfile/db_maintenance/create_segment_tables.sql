-- 学段管理相关表结构

-- 1. 学段配置表
CREATE TABLE IF NOT EXISTS school_segments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER DEFAULT 1,
    segment_name VARCHAR(50) NOT NULL,           -- 小学部、初中部、高中部
    segment_code VARCHAR(10) NOT NULL,           -- PRIMARY, MIDDLE, HIGH
    start_grade VARCHAR(20) NOT NULL,            -- 一年级
    end_grade VARCHAR(20) NOT NULL,              -- 六年级
    start_grade_code VARCHAR(5) NOT NULL,        -- 11
    end_grade_code VARCHAR(5) NOT NULL,          -- 16
    
    -- 毕业设置
    graduation_type VARCHAR(20) DEFAULT 'SEGMENT',  -- SEGMENT/COMPLETE
    next_segment_id INTEGER,                         -- 下一学段ID
    
    -- 重新分班设置
    requires_reclass BOOLEAN DEFAULT 0,             -- 是否需要重新分班
    reclass_strategy VARCHAR(20) DEFAULT 'AUTO',    -- AUTO/MANUAL/KEEP
    
    -- 档案设置
    archive_student_data BOOLEAN DEFAULT 1,         -- 是否归档学生数据
    reset_student_no BOOLEAN DEFAULT 0,             -- 是否重置学号
    
    -- 系统字段
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (next_segment_id) REFERENCES school_segments(id)
);

-- 2. 学段毕业记录表
CREATE TABLE IF NOT EXISTS segment_graduations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    from_segment_id INTEGER NOT NULL,
    to_segment_id INTEGER,                       -- NULL表示完全毕业
    
    -- 毕业信息
    graduation_academic_year VARCHAR(20) NOT NULL,
    graduation_date DATE NOT NULL,
    graduation_type VARCHAR(20) NOT NULL,        -- SEGMENT/COMPLETE
    
    -- 原档案信息
    original_class_id INTEGER NOT NULL,
    original_student_no VARCHAR(50),
    original_grade VARCHAR(20) NOT NULL,
    
    -- 新档案信息（学段毕业时）
    new_class_id INTEGER,
    new_student_no VARCHAR(50),
    new_grade VARCHAR(20),
    
    -- 状态和备注
    status VARCHAR(20) DEFAULT 'COMPLETED',      -- COMPLETED/TRANSFERRED/DROPPED
    notes TEXT,
    
    -- 系统字段
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by INTEGER,
    
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (from_segment_id) REFERENCES school_segments(id),
    FOREIGN KEY (to_segment_id) REFERENCES school_segments(id),
    FOREIGN KEY (original_class_id) REFERENCES classes(id),
    FOREIGN KEY (new_class_id) REFERENCES classes(id)
);

-- 3. 创建索引
CREATE INDEX IF NOT EXISTS idx_school_segments_school ON school_segments(school_id);
CREATE INDEX IF NOT EXISTS idx_school_segments_code ON school_segments(segment_code);
CREATE INDEX IF NOT EXISTS idx_school_segments_grades ON school_segments(start_grade_code, end_grade_code);

CREATE INDEX IF NOT EXISTS idx_segment_graduations_student ON segment_graduations(student_id);
CREATE INDEX IF NOT EXISTS idx_segment_graduations_year ON segment_graduations(graduation_academic_year);
CREATE INDEX IF NOT EXISTS idx_segment_graduations_type ON segment_graduations(graduation_type);
CREATE INDEX IF NOT EXISTS idx_segment_graduations_segments ON segment_graduations(from_segment_id, to_segment_id);

-- 4. 插入默认学段配置（小初一体学校示例）
INSERT OR IGNORE INTO school_segments (
    id, school_id, segment_name, segment_code, start_grade, end_grade,
    start_grade_code, end_grade_code, graduation_type, next_segment_id,
    requires_reclass, reset_student_no
) VALUES 
(1, 1, '小学部', 'PRIMARY', '一年级', '六年级', '11', '16', 'SEGMENT', 2, 1, 1),
(2, 1, '初中部', 'MIDDLE', '七年级', '九年级', '21', '23', 'COMPLETE', NULL, 0, 0);

-- 更新小学部的next_segment_id
UPDATE school_segments SET next_segment_id = 2 WHERE id = 1;