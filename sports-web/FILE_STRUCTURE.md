# Frontend File Structure

## Overview
This document describes the organized file structure of the sports-web frontend application.

## Root Directory
```
sports-web/
├── bakfile/                    # Archived files (35 files)
├── node_modules/               # Dependencies
├── public/                     # Static assets
├── src/                        # Source code
├── index.html                  # Entry HTML
├── package.json                # Dependencies config
├── vite.config.js              # Vite configuration
└── organize_files.ps1          # File organization script
```

## Source Directory Structure

### src/
```
src/
├── components/                 # React components (52 files)
│   ├── PhysicalTest/          # Physical test components
│   │   ├── SplitScoreManagement.jsx
│   │   ├── TestItemConfig.jsx
│   │   ├── PhysicalTestImportExport.jsx
│   │   └── ...
│   ├── PhysicalTestV2/        # V2 physical test components
│   ├── SportsMeet/            # Sports meet components
│   ├── SportsMeetV2/          # V2 sports meet components
│   ├── Common/                # Shared components
│   └── ...
│
├── pages/                      # Page components (27 files)
│   ├── Login.jsx              # Login page
│   ├── Dashboard.jsx          # Dashboard
│   ├── Students.jsx           # Student management
│   ├── Classes.jsx            # Class management
│   ├── Users.jsx              # User management
│   └── ...
│
├── services/                   # API services (8 files)
│   ├── api.js                 # Base API client
│   ├── apiConfig.js           # API configuration
│   ├── authService.js         # Authentication service
│   └── ...
│
├── store/                      # Redux store (10 files)
│   ├── index.js               # Store configuration
│   ├── authSlice.js           # Authentication state
│   ├── dataSlice.js           # Data state
│   ├── physicalTestSlice.js   # Physical test state
│   ├── sportsMeetSlice.js     # Sports meet state
│   └── ...
│
├── utils/                      # Utility functions (8 files)
│   ├── scoringCalculator.js   # Scoring calculation
│   ├── dateUtils.js           # Date utilities
│   ├── validators.js          # Validation functions
│   └── ...
│
├── styles/                     # Global styles (3 files)
│   ├── index.css              # Main styles
│   └── ...
│
├── routes/                     # Route configurations
├── layouts/                    # Layout components
├── hooks/                      # Custom React hooks
├── constants/                  # Constants and configs
├── main.jsx                    # Application entry
└── App.jsx                     # Root component
```

## Key Components

### Physical Test System
- **SplitScoreManagement.jsx**: Main score management interface
  - Student list display
  - Score import/export
  - Score calculation and grading
  - Test record management

- **TestItemConfig.jsx**: Test item configuration
  - Test item CRUD operations
  - Scoring criteria display
  - Grade and gender filtering

- **PhysicalTestImportExport.jsx**: Import/export functionality
  - Excel file import
  - Student matching
  - Data validation
  - Export templates

### Sports Meet System
- Sports meet management
- Event registration
- Results entry
- Statistics and reports

### Common Components
- Navigation
- Forms
- Tables
- Modals
- Loading indicators

## State Management

### Redux Slices
1. **authSlice**: User authentication
   - Login/logout
   - Token management
   - User info

2. **physicalTestSlice**: Physical test data
   - Test records
   - Test items
   - Score calculation
   - Import/export

3. **sportsMeetSlice**: Sports meet data
   - Meet management
   - Event registration
   - Results

4. **dataSlice**: Common data
   - Students
   - Classes
   - Teachers
   - School years

## API Services

### Configuration
- Base URL: `http://localhost:8000`
- API prefix: `/api`
- Authentication: JWT token in `access_token`

### Main Services
- **authService**: Login, logout, token refresh
- **studentService**: Student CRUD operations
- **classService**: Class management
- **physicalTestService**: Test records, scoring
- **sportsMeetService**: Meet and event management

## Utilities

### scoringCalculator.js
Scoring calculation engine:
- BMI calculation
- Vital capacity index
- Running time scoring
- Sit-and-reach scoring
- Rope skipping scoring
- Grade determination (优秀/良好/及格/不及格)

### Other Utilities
- Date formatting
- Data validation
- Field mapping
- Excel processing

## Archived Files (bakfile/)

### Test Files (14 files)
- Component tests
- Route tests
- Store tests
- Test utilities

### Backup Files (13 files)
- Page backups
- Service backups
- Store backups
- Config backups

### Temporary Files (5 files)
- Development test files
- Simplified versions
- Design documents

## Build Configuration

### Vite Config
- Dev server: Port 5173
- Proxy: `/api` → `http://localhost:8000`
- Build output: `dist/`
- Hot module replacement enabled

### Package.json Scripts
```json
{
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview",
  "lint": "eslint src"
}
```

## Development Workflow

### Start Development
```bash
cd sports-web
npm install
npm run dev
```

### Build for Production
```bash
npm run build
```

### Preview Production Build
```bash
npm run preview
```

## File Naming Conventions

### Components
- PascalCase: `SplitScoreManagement.jsx`
- Descriptive names
- `.jsx` extension for React components

### Services
- camelCase: `authService.js`
- Suffix with `Service`
- `.js` extension

### Store Slices
- camelCase: `physicalTestSlice.js`
- Suffix with `Slice`
- `.js` extension

### Utilities
- camelCase: `scoringCalculator.js`
- Descriptive function names
- `.js` extension

## Code Organization Best Practices

### Component Structure
```jsx
// Imports
import React from 'react';
import { useSelector, useDispatch } from 'react-redux';

// Component
const MyComponent = () => {
  // Hooks
  const dispatch = useDispatch();
  const data = useSelector(state => state.data);
  
  // Event handlers
  const handleClick = () => {};
  
  // Render
  return <div>...</div>;
};

export default MyComponent;
```

### Service Structure
```javascript
// API client
import api from './api';

// Service functions
export const getData = async () => {
  const response = await api.get('/endpoint');
  return response.data;
};
```

### Store Slice Structure
```javascript
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

// Async thunks
export const fetchData = createAsyncThunk('slice/fetchData', async () => {
  // API call
});

// Slice
const slice = createSlice({
  name: 'slice',
  initialState: {},
  reducers: {},
  extraReducers: (builder) => {}
});

export default slice.reducer;
```

## Related Documentation
- `bakfile/README.md` - Archived files documentation
- `FRONTEND_CLEANUP_SUMMARY.md` - Cleanup summary
- `PORT_CHANGE_8000.md` - Port configuration
- `SCORING_IMPLEMENTATION.md` - Scoring system details

## Maintenance

### Regular Tasks
- Review and update dependencies
- Clean up unused components
- Update documentation
- Archive old files
- Optimize bundle size

### Code Quality
- Use ESLint for linting
- Follow React best practices
- Write meaningful comments
- Keep components small and focused
- Use TypeScript (future improvement)

## Future Improvements
- [ ] Add TypeScript
- [ ] Improve test coverage
- [ ] Add E2E tests
- [ ] Optimize performance
- [ ] Add error boundaries
- [ ] Improve accessibility
- [ ] Add internationalization
