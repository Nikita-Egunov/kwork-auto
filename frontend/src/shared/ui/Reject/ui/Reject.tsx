import cn from '@/shared/lib'
import React from 'react'


interface RejectProps extends React.ComponentPropsWithRef<'button'> {
  className?: string,
  scale?: number
}
// approve
export const Reject = ({ className, scale = 1, ...props }: RejectProps) => {
  return (
    <button
      className={cn(
        'border border-red-500 rounded-full w-7.5 aspect-square relative',
        className,
      )}
      style={{
        width: `${30 * scale}px`
      }}
      {...props}
    >
      <span style={{ width: `${22 * scale}px` }} className='block w-5.5 border-b border-red-500 absolute top-1/2 left-1/2 -translate-1/2 rotate-45'></span>
      <span style={{ width: `${22 * scale}px` }} className='block w-5.5 border-b border-red-500 absolute top-1/2 left-1/2 -translate-1/2 -rotate-45'></span>
    </button>
  )
}
