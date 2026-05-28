import cn from '@/shared/lib'
import React from 'react'

interface ApproveProps extends React.ComponentPropsWithRef<'button'> {
  className?: string,
  scale?: number
}

export const Approve = ({ className, scale = 1, ...props }: ApproveProps) => {
  return (
    <button
      className={cn(
        'border border-green-500 aspect-square rounded-full flex justify-center items-center',
        className,
      )}
      style={{
        width: `${30 * scale}px`
      }}
      {...props}
    >
      <svg className={cn(

      )}
        style={{
          width: `${22 * scale}px`,
          height: `${22 * scale}px`
        }}
        viewBox="0 0 19 13"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        <line y1="-0.5" x2="16" y2="-0.5" transform="matrix(-0.683914 0.729563 0.729563 0.683914 18.2382 0.683914)" stroke="#00C950" />
        <line y1="-0.5" x2="9" y2="-0.5" transform="matrix(-0.729563 -0.683914 -0.683914 0.729563 6.56604 11.673)" stroke="#00C950" />
      </svg>
    </button>
  )
}
