import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'

const API_BASE_URL = '/api/sports/class-match'

// 辅助函数：获取认证头
const getAuthHeader = (state) => {
    const token = state.auth.token
    return token ? { 'Authorization': `Bearer ${token}` } : {}
}

const handleResponse = async (response, errorMsg) => {
    if (!response.ok) {
        if (response.status === 401) throw new Error('登录已过期，请重新登录')
        if (response.status === 403) throw new Error('权限不足，无法执行此操作')
        throw new Error(errorMsg)
    }
    return await response.json()
}

// 异步 Thunks
export const fetchClassMatches = createAsyncThunk(
    'classMatch/fetchAll',
    async ({ skip = 0, limit = 100 } = {}, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/?skip=${skip}&limit=${limit}`, {
                headers: getAuthHeader(getState())
            })
            return await handleResponse(response, '获取班级赛列表失败')
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

export const fetchClassMatchCalendar = createAsyncThunk(
    'classMatch/fetchCalendar',
    async ({ startDate, endDate }, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/calendar?start_date=${startDate}&end_date=${endDate}`, {
                headers: getAuthHeader(getState())
            })
            return await handleResponse(response, '获取班级赛日历失败')
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

export const createClassMatch = createAsyncThunk(
    'classMatch/create',
    async (matchData, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...getAuthHeader(getState())
                },
                body: JSON.stringify(matchData)
            })
            return await handleResponse(response, '创建班级赛失败')
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

export const updateClassMatch = createAsyncThunk(
    'classMatch/update',
    async ({ id, ...data }, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/${id}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    ...getAuthHeader(getState())
                },
                body: JSON.stringify(data)
            })
            return await handleResponse(response, '更新班级赛失败')
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

export const deleteClassMatch = createAsyncThunk(
    'classMatch/delete',
    async (id, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/${id}`, {
                method: 'DELETE',
                headers: getAuthHeader(getState())
            })
            if (!response.ok) {
                if (response.status === 403) throw new Error('权限不足')
                throw new Error('删除失败')
            }
            return id
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

// 通知相关 Thunks
export const fetchActiveNotices = createAsyncThunk(
    'classMatch/fetchNotices',
    async (_, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/notices/active`, {
                headers: getAuthHeader(getState())
            })
            return await handleResponse(response, '获取通知失败')
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

export const createNotice = createAsyncThunk(
    'classMatch/createNotice',
    async (noticeData, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/notices`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...getAuthHeader(getState())
                },
                body: JSON.stringify(noticeData)
            })
            return await handleResponse(response, '发布通知失败')
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

export const deleteNotice = createAsyncThunk(
    'classMatch/deleteNotice',
    async (id, { getState, rejectWithValue }) => {
        try {
            const response = await fetch(`${API_BASE_URL}/notices/${id}`, {
                method: 'DELETE',
                headers: getAuthHeader(getState())
            })
            if (!response.ok) throw new Error('删除失败')
            return id
        } catch (error) {
            return rejectWithValue(error.message)
        }
    }
)

const classMatchSlice = createSlice({
    name: 'classMatch',
    initialState: {
        items: [],
        calendarData: {},
        notices: [], // 通向走马灯的通知
        loading: false,
        error: null
    },
    reducers: {
        clearError: (state) => { state.error = null }
    },
    extraReducers: (builder) => {
        builder
            // Fetch List
            .addCase(fetchClassMatches.pending, (state) => { state.loading = true })
            .addCase(fetchClassMatches.fulfilled, (state, action) => {
                state.loading = false
                state.items = action.payload
            })
            .addCase(fetchClassMatches.rejected, (state, action) => { state.loading = false; state.error = action.payload })

            // Fetch Calendar
            .addCase(fetchClassMatchCalendar.pending, (state) => { state.loading = true })
            .addCase(fetchClassMatchCalendar.fulfilled, (state, action) => {
                state.loading = false
                state.calendarData = action.payload
            })
            .addCase(fetchClassMatchCalendar.rejected, (state, action) => { state.loading = false; state.error = action.payload })

            // Create/Update/Delete Match
            .addCase(createClassMatch.fulfilled, (state, action) => {
                state.items.unshift(action.payload)
            })
            .addCase(updateClassMatch.fulfilled, (state, action) => {
                const index = state.items.findIndex(m => m.id === action.payload.id)
                if (index !== -1) state.items[index] = action.payload
            })
            .addCase(deleteClassMatch.fulfilled, (state, action) => {
                state.items = state.items.filter(m => m.id !== action.payload)
            })

            // Notice Reducers
            .addCase(fetchActiveNotices.fulfilled, (state, action) => {
                state.notices = action.payload
            })
            .addCase(createNotice.fulfilled, (state, action) => {
                state.notices.unshift(action.payload)
            })
            .addCase(deleteNotice.fulfilled, (state, action) => {
                state.notices = state.notices.filter(n => n.id !== action.payload)
            })
    }
})

export const { clearError } = classMatchSlice.actions
export default classMatchSlice.reducer
