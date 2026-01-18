import React from 'react'
import { screen, waitFor, fireEvent } from '@testing-library/react'
import { MemoryRouter, Routes, Route } from 'react-router-dom'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { renderWithProviders, createTestStore } from '../test/test-utils'
import { sportsRoutes, checkV2Permission, filterMenuByPermissions, sportsMenuItems } from './sportsRoutes'

// Mock components to avoid complex rendering
vi.mock('../components/PhysicalTestV2/Dashboard/PhysicalTestDashboard', () => ({
  default: () => React.createElement('div', { 'data-testid': 'physical-test-dashboard' }, 'Physical Test Dashboard')
}))

vi.mock('../components/PhysicalTestV2/TestItems/TestItemsManagement', () => ({
  default: () => React.createElement('div', { 'data-testid': 'test-items-management' }, 'Test Items Management')
}))

vi.mock('../components/PhysicalTestV2/TestRecords/TestRecordsTable', () => ({
  default: () => React.createElement('div', { 'data-testid': 'test-records-table' }, 'Test Records Table')
}))

vi.mock('../components/PhysicalTestV2/Statistics/StatisticsOverview', () => ({
  default: () => React.createElement('div', { 'data-testid': 'statistics-overview' }, 'Statistics Overview')
}))

vi.mock('../components/PhysicalTestV2/Reports/ExportManager', () => ({
  default: () => React.createElement('div', { 'data-testid': 'export-manager' }, 'Export Manager')
}))

vi.mock('../components/SportsMeetV2/Dashboard/SportsMeetDashboard', () => ({
  default: () => React.createElement('div', { 'data-testid': 'sports-meet-dashboard' }, 'Sports Meet Dashboard')
}))

vi.mock('../components/SportsMeetV2/MeetManagement/SportsMeetList', () => ({
  default: () => React.createElement('div', { 'data-testid': 'sports-meet-list' }, 'Sports Meet List')
}))

vi.mock('../components/SportsMeetV2/Events/EventsManagement', () => ({
  default: () => React.createElement('div', { 'data-testid': 'events-management' }, 'Events Management')
}))

vi.mock('../components/SportsMeetV2/Registration/RegistrationTable', () => ({
  default: () => React.createElement('div', { 'data-testid': 'registration-table' }, 'Registration Table')
}))

vi.mock('../components/SportsMeetV2/Results/ResultsEntry', () => ({
  default: () => React.createElement('div', { 'data-testid': 'results-entry' }, 'Results Entry')
}))

// Mock navigate function
const mockNavigate = vi.fn()
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom')
  return {
    ...actual,
    useNavigate: () => mockNavigate
  }
})

describe('Sports V2 Routes Integration Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
    mockNavigate.mockClear()
  })

  describe('Route Authentication and Authorization', () => {
    test('should redirect to login when not authenticated', () => {
      // Clear authentication
      localStorage.removeItem('v2_token')
      
      const TestComponent = () => 
        React.createElement(MemoryRouter, { initialEntries: ['/sports-v2/dashboard'] },
          React.createElement(Routes, null,
            ...sportsRoutes.map((route, index) => 
              React.createElement(Route, { key: index, path: route.path, element: route.element })
            ),
            React.createElement(Route, { 
              path: '/login-v2', 
              element: React.createElement('div', { 'data-testid': 'login-page' }, 'Login Page') 
            })
          )
        )

      renderWithProviders(React.createElement(TestComponent))
      
      expect(screen.getByTestId('login-page')).toBeInTheDocument()
    })

    test('should render component when authenticated with proper permissions', () => {
      // Set up authentication
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', JSON.stringify(['sports_view', 'physical_test_view']))
      
      const TestComponent = () =>
        React.createElement(MemoryRouter, { initialEntries: ['/sports-v2/dashboard'] },
          React.createElement(Routes, null,
            ...sportsRoutes.map((route, index) => 
              React.createElement(Route, { key: index, path: route.path, element: route.element })
            )
          )
        )

      renderWithProviders(React.createElement(TestComponent))
      
      expect(screen.getByTestId('physical-test-dashboard')).toBeInTheDocument()
    })

    test('should redirect to unauthorized when lacking permissions', () => {
      // Set up authentication without required permissions
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', JSON.stringify(['basic_view']))
      
      const TestComponent = () =>
        React.createElement(MemoryRouter, { initialEntries: ['/sports-v2/physical-test/items'] },
          React.createElement(Routes, null,
            ...sportsRoutes.map((route, index) => 
              React.createElement(Route, { key: index, path: route.path, element: route.element })
            ),
            React.createElement(Route, { 
              path: '/unauthorized', 
              element: React.createElement('div', { 'data-testid': 'unauthorized-page' }, 'Unauthorized') 
            })
          )
        )

      renderWithProviders(React.createElement(TestComponent))
      
      expect(screen.getByTestId('unauthorized-page')).toBeInTheDocument()
    })

    test('should allow admin access to all routes', () => {
      // Set up admin authentication
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', JSON.stringify(['admin']))
      
      const TestComponent = () =>
        React.createElement(MemoryRouter, { initialEntries: ['/sports-v2/physical-test/items'] },
          React.createElement(Routes, null,
            ...sportsRoutes.map((route, index) => 
              React.createElement(Route, { key: index, path: route.path, element: route.element })
            )
          )
        )

      renderWithProviders(React.createElement(TestComponent))
      
      expect(screen.getByTestId('test-items-management')).toBeInTheDocument()
    })
  })

  describe('Route Navigation and State Synchronization', () => {
    beforeEach(() => {
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', JSON.stringify(['admin']))
    })

    test('should navigate to correct components for physical test routes', async () => {
      const physicalTestRoutes = [
        { path: '/sports-v2/physical-test/dashboard', testId: 'physical-test-dashboard' },
        { path: '/sports-v2/physical-test/items', testId: 'test-items-management' },
        { path: '/sports-v2/physical-test/records', testId: 'test-records-table' },
        { path: '/sports-v2/physical-test/statistics', testId: 'statistics-overview' },
        { path: '/sports-v2/physical-test/export', testId: 'export-manager' }
      ]

      for (const route of physicalTestRoutes) {
        const TestComponent = () =>
          React.createElement(MemoryRouter, { initialEntries: [route.path] },
            React.createElement(Routes, null,
              ...sportsRoutes.map((r, index) => 
                React.createElement(Route, { key: index, path: r.path, element: r.element })
              )
            )
          )

        const { unmount } = renderWithProviders(React.createElement(TestComponent))
        
        await waitFor(() => {
          expect(screen.getByTestId(route.testId)).toBeInTheDocument()
        })
        
        unmount()
      }
    })

    test('should navigate to correct components for sports meet routes', async () => {
      const sportsMeetRoutes = [
        { path: '/sports-v2/sports-meet/dashboard', testId: 'sports-meet-dashboard' },
        { path: '/sports-v2/sports-meet/meets', testId: 'sports-meet-list' },
        { path: '/sports-v2/sports-meet/events', testId: 'events-management' },
        { path: '/sports-v2/sports-meet/registration', testId: 'registration-table' },
        { path: '/sports-v2/sports-meet/results', testId: 'results-entry' }
      ]

      for (const route of sportsMeetRoutes) {
        const TestComponent = () =>
          React.createElement(MemoryRouter, { initialEntries: [route.path] },
            React.createElement(Routes, null,
              ...sportsRoutes.map((r, index) => 
                React.createElement(Route, { key: index, path: r.path, element: r.element })
              )
            )
          )

        const { unmount } = renderWithProviders(React.createElement(TestComponent))
        
        await waitFor(() => {
          expect(screen.getByTestId(route.testId)).toBeInTheDocument()
        })
        
        unmount()
      }
    })
  })

  describe('Permission Checking Functions', () => {
    test('checkV2Permission should work correctly', () => {
      // Test with admin permission
      localStorage.setItem('v2_user_permissions', JSON.stringify(['admin']))
      expect(checkV2Permission(['sports_view'])).toBe(true)
      expect(checkV2Permission(['any_permission'])).toBe(true)

      // Test with specific permissions
      localStorage.setItem('v2_user_permissions', JSON.stringify(['sports_view', 'physical_test_view']))
      expect(checkV2Permission(['sports_view'])).toBe(true)
      expect(checkV2Permission(['physical_test_view'])).toBe(true)
      expect(checkV2Permission(['sports_meet_manage'])).toBe(false)

      // Test with no permissions
      localStorage.setItem('v2_user_permissions', JSON.stringify([]))
      expect(checkV2Permission(['sports_view'])).toBe(false)

      // Test with empty required permissions
      expect(checkV2Permission([])).toBe(false)
    })

    test('filterMenuByPermissions should filter menu items correctly', () => {
      // Test with admin permissions
      localStorage.setItem('v2_user_permissions', JSON.stringify(['admin']))
      const adminFilteredMenu = filterMenuByPermissions(sportsMenuItems)
      expect(adminFilteredMenu).toHaveLength(1) // Should include all items

      // Test with limited permissions
      localStorage.setItem('v2_user_permissions', JSON.stringify(['physical_test_view']))
      const limitedFilteredMenu = filterMenuByPermissions(sportsMenuItems)
      
      // Should filter out items that require permissions not held by user
      expect(limitedFilteredMenu).toHaveLength(1)
      expect(limitedFilteredMenu[0].children).toBeDefined()

      // Test with no permissions
      localStorage.setItem('v2_user_permissions', JSON.stringify([]))
      const noPermFilteredMenu = filterMenuByPermissions(sportsMenuItems)
      
      // Should still have some items (those without permission requirements)
      expect(Array.isArray(noPermFilteredMenu)).toBe(true)
    })
  })

  describe('Route Metadata and Breadcrumbs', () => {
    test('should have correct metadata for all routes', () => {
      const routesWithMeta = sportsRoutes.filter(route => route.meta)
      
      routesWithMeta.forEach(route => {
        expect(route.meta).toHaveProperty('title')
        expect(route.meta).toHaveProperty('breadcrumb')
        expect(Array.isArray(route.meta.breadcrumb)).toBe(true)
        expect(route.meta.breadcrumb.length).toBeGreaterThan(0)
      })
    })

    test('should have consistent breadcrumb structure', () => {
      const routesWithMeta = sportsRoutes.filter(route => route.meta)
      
      routesWithMeta.forEach(route => {
        const breadcrumb = route.meta.breadcrumb
        
        // All breadcrumbs should start with '体育系统V2'
        expect(breadcrumb[0]).toBe('体育系统V2')
        
        // Physical test routes should have consistent structure
        if (route.path.includes('/physical-test/')) {
          expect(breadcrumb[1]).toBe('体测系统')
        }
        
        // Sports meet routes should have consistent structure
        if (route.path.includes('/sports-meet/')) {
          expect(breadcrumb[1]).toBe('运动会系统')
        }
      })
    })
  })

  describe('Menu Configuration', () => {
    test('should have valid menu structure', () => {
      expect(Array.isArray(sportsMenuItems)).toBe(true)
      expect(sportsMenuItems.length).toBeGreaterThan(0)
      
      const mainMenu = sportsMenuItems[0]
      expect(mainMenu).toHaveProperty('key')
      expect(mainMenu).toHaveProperty('label')
      expect(mainMenu).toHaveProperty('children')
      expect(Array.isArray(mainMenu.children)).toBe(true)
    })

    test('should have correct menu item structure', () => {
      const mainMenu = sportsMenuItems[0]
      
      mainMenu.children.forEach(submenu => {
        expect(submenu).toHaveProperty('key')
        expect(submenu).toHaveProperty('label')
        
        if (submenu.children) {
          submenu.children.forEach(item => {
            expect(item).toHaveProperty('key')
            expect(item).toHaveProperty('label')
            
            if (item.path) {
              expect(typeof item.path).toBe('string')
              expect(item.path.startsWith('/sports-v2')).toBe(true)
            }
          })
        }
      })
    })
  })

  describe('User Interface State Synchronization', () => {
    test('should maintain authentication state across route changes', async () => {
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', JSON.stringify(['admin']))
      
      const TestComponent = () => {
        const [currentPath, setCurrentPath] = React.useState('/sports-v2/dashboard')
        
        return React.createElement('div', null,
          React.createElement('button', {
            'data-testid': 'navigate-to-items',
            onClick: () => setCurrentPath('/sports-v2/physical-test/items')
          }, 'Navigate to Items'),
          React.createElement('button', {
            'data-testid': 'navigate-to-records',
            onClick: () => setCurrentPath('/sports-v2/physical-test/records')
          }, 'Navigate to Records'),
          React.createElement(MemoryRouter, { key: currentPath, initialEntries: [currentPath] },
            React.createElement(Routes, null,
              ...sportsRoutes.map((route, index) => 
                React.createElement(Route, { key: index, path: route.path, element: route.element })
              )
            )
          )
        )
      }

      renderWithProviders(React.createElement(TestComponent))
      
      // Initial state
      expect(screen.getByTestId('physical-test-dashboard')).toBeInTheDocument()
      
      // Navigate to items
      fireEvent.click(screen.getByTestId('navigate-to-items'))
      await waitFor(() => {
        expect(screen.getByTestId('test-items-management')).toBeInTheDocument()
      })
      
      // Navigate to records
      fireEvent.click(screen.getByTestId('navigate-to-records'))
      await waitFor(() => {
        expect(screen.getByTestId('test-records-table')).toBeInTheDocument()
      })
    })

    test('should handle permission changes during navigation', () => {
      // Start with full permissions
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', JSON.stringify(['admin']))
      
      const TestComponent = () =>
        React.createElement(MemoryRouter, { initialEntries: ['/sports-v2/physical-test/items'] },
          React.createElement(Routes, null,
            ...sportsRoutes.map((route, index) => 
              React.createElement(Route, { key: index, path: route.path, element: route.element })
            ),
            React.createElement(Route, { 
              path: '/unauthorized', 
              element: React.createElement('div', { 'data-testid': 'unauthorized-page' }, 'Unauthorized') 
            })
          )
        )

      const { rerender } = renderWithProviders(React.createElement(TestComponent))
      
      // Should render with admin permissions
      expect(screen.getByTestId('test-items-management')).toBeInTheDocument()
      
      // Remove permissions
      localStorage.setItem('v2_user_permissions', JSON.stringify(['basic_view']))
      
      // Re-render with new permissions
      rerender(React.createElement(TestComponent))
      
      // Should redirect to unauthorized
      expect(screen.getByTestId('unauthorized-page')).toBeInTheDocument()
    })
  })

  describe('Error Handling and Edge Cases', () => {
    test('should handle invalid localStorage data gracefully', () => {
      localStorage.setItem('v2_token', 'valid-token')
      localStorage.setItem('v2_user_permissions', 'invalid-json')
      
      expect(() => {
        checkV2Permission(['sports_view'])
      }).not.toThrow()
      
      // Should default to empty permissions
      expect(checkV2Permission(['sports_view'])).toBe(false)
    })

    test('should handle missing localStorage data', () => {
      localStorage.clear()
      
      expect(() => {
        checkV2Permission(['sports_view'])
      }).not.toThrow()
      
      expect(checkV2Permission(['sports_view'])).toBe(false)
    })

    test('should handle empty menu items array', () => {
      expect(() => {
        filterMenuByPermissions([])
      }).not.toThrow()
      
      const result = filterMenuByPermissions([])
      expect(Array.isArray(result)).toBe(true)
      expect(result.length).toBe(0)
    })
  })
})

/**
 * Feature: sports-systems-v2-integration, Property 11: User interface state synchronization
 * 
 * This test suite validates that the V2 sports system routing correctly maintains
 * user interface state synchronization across navigation, authentication changes,
 * and permission updates. It ensures that:
 * 
 * 1. Route authentication guards work correctly
 * 2. Permission-based access control is enforced
 * 3. Navigation state is properly synchronized
 * 4. UI components render correctly based on route state
 * 5. Authentication and permission changes are reflected in real-time
 * 6. Error conditions are handled gracefully
 * 
 * **Validates: Requirements 3.3**
 */