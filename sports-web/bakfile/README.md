# Frontend Archived Files

## Overview
This directory contains archived frontend files that are not essential for the system to run. These files have been moved here to keep the main directory clean and organized.

## Archive Date
2026-01-15

## Archived File Categories

### 1. Test Files (14 files)
Test files for components, routes, and store slices:
- `src/routes/routeIntegration.test.js`
- `src/routes/sportsV2Routes.test.js`
- `src/store/physicalTestSlice.test.js`
- `src/store/sportsMeetSlice.test.js`
- `src/store/authSliceV2Test.js`
- `src/components/PhysicalTestV2/Dashboard/PhysicalTestDashboard.test.jsx`
- `src/components/PhysicalTestV2/TestItems/TestItemsManagement.test.jsx`
- `src/components/SportsMeetV2/Dashboard/MeetOverview.test.jsx`
- `src/components/SportsMeetV2/Dashboard/RegistrationStatus.test.jsx`
- `src/components/SportsMeetV2/Dashboard/SportsMeetDashboard.test.jsx`
- `src/components/SportsMeetV2/Events/EventsManagement.test.jsx`
- `src/components/SportsMeetV2/MeetManagement/SportsMeetList.test.jsx`
- `src/components/SportsMeetV2/Registration/RegistrationTable.test.jsx`
- `src/components/SportsMeetV2/Results/ResultsEntry.test.jsx`
- `src/layouts/SportsV2Layout.test.jsx`
- `src/components/PhysicalTest/PhysicalTestStudentListTest.jsx`
- `src/test/test-utils.jsx`

### 2. Backup Files (13 files)
Backup versions of core files:
- `src/pages/Classes.jsx.backup`
- `src/pages/Dashboard.jsx.backup`
- `src/pages/Login.jsx.backup`
- `src/pages/Students.jsx.backup`
- `src/pages/Users.jsx.backup`
- `src/services/api.js.backup`
- `src/store/authSlice.js.backup`
- `src/store/dataSlice.js.backup`
- `src/store/physicalTestSlice.js.backup`
- `src/store/sportsMeetSlice.js.backup`
- `package-lock.json.backup_20260113_144144`
- `package.json.backup_20260113_144144`
- `src/components/PhysicalTest/SplitScoreManagement.jsx.backup_20260113_005509`

### 3. Temporary/Development Files (5 files)
- `src/test-auth-import.js` - Authentication import test
- `src/TestRedux.jsx` - Redux testing component
- `src/SchoolYearManagementDesign.md` - Design document
- `src/pages/LoginV2Simple.jsx` - Simplified V2 login page
- `src/pages/ClassesV2_Layout_Optimized.jsx` - Optimized layout version

## Total Archived Files
**35 files** moved to bakfile

## Core Files Retained
The main directory now contains only essential files:
- **Components**: 52 files
- **Pages**: 27 files
- **Services**: 8 files
- **Store**: 10 files
- **Utils**: 8 files
- **Styles**: 3 files

## Usage Instructions

### Restore a File
If you need to restore a file from the archive:
```bash
# Windows
copy bakfile\src\<path>\<filename> src\<path>\

# Linux/Mac
cp bakfile/src/<path>/<filename> src/<path>/
```

### Delete Archive
If you're certain you don't need these files:
```bash
# Windows
rmdir /s /q bakfile

# Linux/Mac
rm -rf bakfile
```

### Search Archive
To find a specific file:
```bash
# Windows
dir /s /b bakfile\*<filename>*

# Linux/Mac
find bakfile -name "*<filename>*"
```

## Notes
- All archived files are non-essential for system operation
- Test files can be restored if you need to run tests
- Backup files are redundant if you use Git version control
- Temporary files were used during development and are no longer needed

## Safety
✅ Safe to delete - All archived files are not required for the system to run
✅ Backed up - If using Git, all files are in version history
✅ Restorable - Files can be restored from this archive if needed
