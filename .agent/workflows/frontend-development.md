---
description: How to develop frontend features for the Sports Meet application
---

# Frontend Development Workflow

Follow this workflow when developing frontend features.

## 1. Environment Setup (One-time or when dependencies change)

Ensure dependencies are installed:
```bash
cd sports-web
npm install
```

## 2. Development Server

Start the vite development server:
// turbo
```bash
cd sports-web
npm run dev
```
*Note: The server runs on http://localhost:5173 by default.*

## 3. Implementation Steps

1.  **Component Creation**:
    - Create components in `src/components` (atomic/reusable) or `src/pages` (views).
    - Use Ant Design components (`antd`) for UI.
    - specialized charts in `src/components/charts` using `@ant-design/charts`.

2.  **State Management**:
    - Use Redux Toolkit slices in `src/store/slices`.
    - API calls should be handled via `createAsyncThunk` or RTK Query.

3.  **Routing**:
    - Define routes in `src/router` (using React Router v7).

4.  **API Integration**:
    - Use `src/api` or configured axios instance for backend requests.
    - Ensure backend is running on `http://localhost:8000`.

## 4. Verification

1.  **Unit Tests**:
    Run vitest for logic verification:
    ```bash
    cd sports-web
    npm run test
    ```

2.  **Linting**:
    Check for code style issues:
    ```bash
    cd sports-web
    npm run lint
    ```

3.  **Manual Verification**:
    - Open browser to check UI/UX.
    - Verify responsiveness and error states.
