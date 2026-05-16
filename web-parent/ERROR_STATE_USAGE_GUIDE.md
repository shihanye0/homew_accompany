# Error State Components Usage Guide

## Overview

This guide demonstrates how to use the enhanced `ErrorState` and `ErrorBoundary` components with animations and improved user experience.

## Components

### 1. ErrorState Component

Enhanced error display component with shake and fade-in animations.

#### Features
- **Shake Animation**: Errors appear with a shake effect to grab attention
- **Fade-in Animation**: Content smoothly fades in over 200ms
- **Loading State**: Retry button shows loading state during async operations
- **Error Types**: Supports network, auth, server, and unknown error types
- **User Guidance**: Provides recovery guidance for each error type
- **Hover Effects**: Interactive button animations

#### Basic Usage

```tsx
import ErrorState from '@/components/Common/ErrorState';

// Simple error display
<ErrorState />

// Network error with retry
<ErrorState 
  type="network"
  onRetry={async () => {
    await refetchData();
  }}
/>

// Custom error message
<ErrorState 
  type="server"
  message="数据库连接失败"
  onRetry={handleRetry}
/>

// Error without retry button
<ErrorState 
  type="auth"
  showRetry={false}
/>
```

#### Error Types

1. **Network Error** (`type="network"`)
   - Yellow warning icon
   - Guidance: Check network connection
   - Use for: API connection failures, timeout errors

2. **Auth Error** (`type="auth"`)
   - Red lock icon
   - Guidance: Re-login required
   - Use for: 401/403 errors, expired tokens

3. **Server Error** (`type="server"`)
   - Red error icon
   - Guidance: Server issues, try later
   - Use for: 500 errors, server crashes

4. **Unknown Error** (`type="unknown"`)
   - Gray error icon
   - Guidance: Generic retry message
   - Use for: Unexpected errors, fallback

#### Integration Example

```tsx
import { useState, useEffect } from 'react';
import ErrorState from '@/components/Common/ErrorState';
import LoadingState from '@/components/Common/LoadingState';

function DataDisplay() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await api.getData();
      setData(response);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) return <LoadingState />;
  
  if (error) {
    // Determine error type
    const errorType = error.response?.status === 401 ? 'auth' 
                    : error.response?.status >= 500 ? 'server'
                    : error.message.includes('network') ? 'network'
                    : 'unknown';
    
    return (
      <ErrorState 
        type={errorType}
        message={error.message}
        onRetry={fetchData}
      />
    );
  }

  return <div>{/* Display data */}</div>;
}
```

### 2. ErrorBoundary Component

React error boundary with fade-in animation and reset functionality.

#### Features
- **Error Catching**: Catches all JavaScript errors in child component tree
- **Fade-in Animation**: Error UI smoothly fades in
- **Reset Functionality**: Allows users to recover from errors
- **Home Navigation**: Provides quick navigation to home page
- **Error Details**: Optional display of error stack (development mode)
- **Custom Fallback**: Support for custom error UI
- **Dark Mode**: Supports light and dark themes

#### Basic Usage

```tsx
import ErrorBoundary from '@/components/Common/ErrorBoundary';

// Wrap your app or specific components
<ErrorBoundary>
  <YourComponent />
</ErrorBoundary>

// With reset callback
<ErrorBoundary onReset={() => window.location.reload()}>
  <YourComponent />
</ErrorBoundary>

// Show error details (development mode)
<ErrorBoundary showDetails={process.env.NODE_ENV === 'development'}>
  <YourComponent />
</ErrorBoundary>

// Custom fallback UI
<ErrorBoundary fallback={<CustomErrorUI />}>
  <YourComponent />
</ErrorBoundary>
```

#### App-Level Integration

```tsx
// src/App.tsx
import ErrorBoundary from '@/components/Common/ErrorBoundary';
import { BrowserRouter } from 'react-router-dom';

function App() {
  return (
    <ErrorBoundary 
      showDetails={import.meta.env.DEV}
      onReset={() => {
        // Clear any cached state
        localStorage.clear();
        window.location.reload();
      }}
    >
      <BrowserRouter>
        <Routes>
          {/* Your routes */}
        </Routes>
      </BrowserRouter>
    </ErrorBoundary>
  );
}
```

#### Route-Level Error Boundaries

```tsx
// Wrap individual routes for granular error handling
<Routes>
  <Route path="/dashboard" element={
    <ErrorBoundary onReset={() => navigate('/')}>
      <Dashboard />
    </ErrorBoundary>
  } />
  
  <Route path="/settings" element={
    <ErrorBoundary onReset={() => navigate('/')}>
      <Settings />
    </ErrorBoundary>
  } />
</Routes>
```

#### Component-Level Error Boundaries

```tsx
// Wrap specific components that might fail
function Dashboard() {
  return (
    <div>
      <Header />
      
      <ErrorBoundary fallback={<ChartErrorFallback />}>
        <ComplexChart />
      </ErrorBoundary>
      
      <ErrorBoundary fallback={<TableErrorFallback />}>
        <DataTable />
      </ErrorBoundary>
    </div>
  );
}
```

## Animation Details

### ErrorState Animations

1. **Shake Animation** (500ms)
   - Triggers on component mount
   - Horizontal shake: -10, 10, -10, 10, -5, 5, 0
   - Easing: easeInOut
   - Purpose: Grab user attention

2. **Fade-in Animation** (300ms)
   - Content fades from opacity 0 to 1
   - Slides up 20px
   - Easing: easeOut
   - Purpose: Smooth content appearance

3. **Button Hover** (150ms)
   - Scale: 1.0 → 1.05
   - Purpose: Interactive feedback

4. **Button Tap** (100ms)
   - Scale: 1.0 → 0.95
   - Purpose: Click feedback

### ErrorBoundary Animations

1. **Fade-in Animation** (300ms)
   - Opacity: 0 → 1
   - Scale: 0.95 → 1.0
   - Easing: easeOut
   - Purpose: Smooth error UI appearance

2. **Button Interactions**
   - Same as ErrorState (hover and tap)

## Accessibility

Both components are fully accessible:

- ✅ Keyboard navigation support
- ✅ ARIA labels and roles
- ✅ Screen reader compatible
- ✅ Focus indicators
- ✅ High contrast support
- ✅ Respects prefers-reduced-motion

## Best Practices

### 1. Choose the Right Error Type

```tsx
// Network errors
<ErrorState type="network" onRetry={refetch} />

// Authentication errors
<ErrorState type="auth" showRetry={false} />

// Server errors
<ErrorState type="server" onRetry={refetch} />

// Unknown/generic errors
<ErrorState type="unknown" onRetry={refetch} />
```

### 2. Provide Meaningful Error Messages

```tsx
// ❌ Bad: Generic message
<ErrorState message="Error occurred" />

// ✅ Good: Specific, actionable message
<ErrorState 
  type="network"
  message="无法连接到服务器 (api.example.com)，请检查网络连接"
/>
```

### 3. Handle Async Retry Operations

```tsx
const handleRetry = async () => {
  try {
    await refetchData();
    // Success - component will re-render with data
  } catch (error) {
    // Error - ErrorState will remain visible
    console.error('Retry failed:', error);
  }
};

<ErrorState onRetry={handleRetry} />
```

### 4. Use Error Boundaries Strategically

```tsx
// ✅ Good: Granular boundaries
<ErrorBoundary>
  <CriticalFeature />
</ErrorBoundary>
<ErrorBoundary>
  <AnotherFeature />
</ErrorBoundary>

// ❌ Bad: Single boundary for everything
<ErrorBoundary>
  <CriticalFeature />
  <AnotherFeature />
  <ThirdFeature />
</ErrorBoundary>
```

### 5. Development vs Production

```tsx
// Show details in development, hide in production
<ErrorBoundary 
  showDetails={import.meta.env.DEV}
  onReset={() => {
    if (import.meta.env.PROD) {
      // Log to error tracking service
      logErrorToService(error);
    }
    window.location.reload();
  }}
>
  <App />
</ErrorBoundary>
```

## Testing

### Testing ErrorState

```tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import ErrorState from '@/components/Common/ErrorState';

test('should call onRetry when retry button is clicked', async () => {
  const onRetry = vi.fn();
  render(<ErrorState onRetry={onRetry} />);
  
  const retryButton = screen.getByRole('button', { name: /重试/ });
  fireEvent.click(retryButton);
  
  await waitFor(() => {
    expect(onRetry).toHaveBeenCalledTimes(1);
  });
});
```

### Testing ErrorBoundary

```tsx
import { render, screen } from '@testing-library/react';
import ErrorBoundary from '@/components/Common/ErrorBoundary';

const ThrowError = () => {
  throw new Error('Test error');
};

test('should catch and display errors', () => {
  render(
    <ErrorBoundary>
      <ThrowError />
    </ErrorBoundary>
  );
  
  expect(screen.getByText('页面出错了')).toBeInTheDocument();
});
```

## Migration from Old ErrorState

If you're upgrading from the old ErrorState component:

```tsx
// Old (still works)
<ErrorState type="network" onRetry={handleRetry} />

// New features available
<ErrorState 
  type="network" 
  onRetry={handleRetry}
  // Now includes:
  // - Shake animation on mount
  // - Fade-in animation
  // - User guidance text
  // - Improved loading state
  // - Better button animations
/>
```

No breaking changes - all existing code continues to work!

## Performance Considerations

- Animations use GPU acceleration (transform, opacity)
- Respects `prefers-reduced-motion` for accessibility
- Minimal re-renders with proper state management
- Lazy loading of error details (only when showDetails=true)

## Browser Support

- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support
- Mobile browsers: ✅ Full support

## Related Components

- `LoadingState` - For loading states
- `EmptyState` - For empty data states
- `SkeletonLoader` - For skeleton loading
- `LoadingButton` - For button loading states

## Support

For issues or questions:
1. Check the test files for usage examples
2. Review the component source code
3. Consult the main UI/UX optimization spec
