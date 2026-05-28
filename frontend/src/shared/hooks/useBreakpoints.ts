import { useEffect, useState, useCallback } from "react"

type BreakpointCallbacks = {
  [K in 'sm' | 'md' | 'lg' | 'xl' | '2xl']?: () => void
}

export const useBreakpoints = () => {
  const [windowWidth, setWindowWidth] = useState(window.innerWidth)

  useEffect(() => {
    const handleResize = () => setWindowWidth(window.innerWidth)
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  const onBreakpoint = useCallback((callbacks: BreakpointCallbacks) => {
    if (windowWidth < 640 && callbacks.sm) {
      callbacks.sm()
    } else if (windowWidth >= 640 && windowWidth < 768 && callbacks.md) {
      callbacks.md()
    } else if (windowWidth >= 768 && windowWidth < 1024 && callbacks.lg) {
      callbacks.lg()
    } else if (windowWidth >= 1024 && windowWidth < 1280 && callbacks.xl) {
      callbacks.xl()
    } else if (windowWidth >= 1280 && callbacks['2xl']) {
      callbacks['2xl']()
    }
  }, [windowWidth])

  return { windowWidth, onBreakpoint }
}