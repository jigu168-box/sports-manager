# National Standards API Fix

## Issue
After unifying ports to 8000, the Test Item Configuration page couldn't access the national standards API, returning 404 errors:
```
GET /api/national-standards/versions/active - 404 Not Found
```

## Root Cause
The `complete_server.py` was missing the `national_standards` router import and registration.

## Solution

### Files Modified
- `sports-api/complete_server.py`

### Changes Made

#### 1. Added Router Import
```python
# Import national standards router
from routes.national_standards import router as national_standards_router
```

#### 2. Registered Router
```python
# Register national standards router
app.include_router(national_standards_router)
```

#### 3. Updated Startup Info
```python
print("  📋 国家标准: /api/national-standards/*")
```

## Verification

### Test Active Version Endpoint
```bash
curl http://localhost:8000/api/national-standards/versions/active
```

**Response:**
```json
{
  "success": true,
  "message": "获取激活版本成功",
  "data": {
    "id": 2,
    "version_name": "2014年修订版",
    "version_code": "V2014",
    "description": "国家学生体质健康标准2014年修订版",
    "release_date": "2014-07-01",
    "effective_date": "2014-09-01",
    "status": "active",
    "is_default": true
  }
}
```

### Test Items Endpoint
```bash
curl http://localhost:8000/api/national-standards/items
```

**Response:**
```json
{
  "success": true,
  "message": "获取测试项目成功",
  "data": {
    "items": [...],  // 212 test items
    "total": 212,
    "version_id": 2
  }
}
```

## Available Endpoints

All national standards endpoints are now accessible:

### Version Management
- `GET /api/national-standards/versions` - Get all versions
- `GET /api/national-standards/versions/active` - Get active version
- `GET /api/national-standards/versions/{version_id}/items` - Get items by version

### Test Items
- `GET /api/national-standards/items` - Get all test items (with filters)
- `GET /api/national-standards/items/{item_id}` - Get single item
- `PUT /api/national-standards/items/{item_id}` - Update item

### Statistics
- `GET /api/national-standards/statistics` - Get statistics

## Frontend Impact

The Test Item Configuration page (`TestItemConfig.jsx`) now works correctly:
- ✅ Loads active version
- ✅ Displays 212 test items
- ✅ Shows scoring criteria
- ✅ Filters by grade and gender
- ✅ Updates test items

## Server Startup

When starting the server, you'll now see:
```
📋 可用API (仅V2):
  🔐 认证管理: /api/v2/auth/*
  🎓 学生管理: /api/v2/academic/students/*
  🏫 班级管理: /api/v2/academic/classes/*
  📅 学年管理: /api/v2/academic-year/*
  🏃 体测系统: /api/v2/sports/tests/*
  🏆 运动会: /api/v2/sports/meets/*
  📊 数据同步: /api/v2/sports/data-sync/*
  ⚙️  系统管理: /api/v2/admin/*
  📋 国家标准: /api/national-standards/*  ← NEW!
```

## Testing Checklist

- [x] Server starts without errors
- [x] Active version endpoint returns data
- [x] Items endpoint returns 212 items
- [x] Frontend Test Item Config page loads
- [x] Scoring criteria display correctly
- [x] Grade/gender filters work
- [x] Item updates work

## Related Files

- `sports-api/complete_server.py` - Main server file
- `sports-api/routes/national_standards.py` - National standards router
- `sports-api/models_national_standards.py` - Database models
- `sports-web/src/components/PhysicalTest/TestItemConfig.jsx` - Frontend component

## Notes

- The national standards API uses the `/api/national-standards` prefix (not `/api/v2`)
- Database contains 212 test items across all grades and genders
- All items have scoring criteria (excellent, good, pass levels)
- The active version is "2014年修订版" (V2014)

## Status

✅ **FIXED** - National standards API is now fully functional on port 8000
