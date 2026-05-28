import cn from '@/shared/lib'
import React, { useRef, useEffect } from 'react'

interface TextareaProps extends React.ComponentPropsWithoutRef<'textarea'> {
  className?: string
}

export const Textarea = ({
  className,
  onInput, // принимаем внешний onInput
  ...props
}: TextareaProps) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const adjustHeight = () => {
    const textarea = textareaRef.current
    if (textarea) {
      textarea.style.height = 'auto'
      textarea.style.height = `${textarea.scrollHeight}px`
    }
  }

  const handleInput = (e: React.InputEvent<HTMLTextAreaElement>) => {
    adjustHeight() // сначала наш внутренний обработчик
    onInput?.(e) // потом вызываем внешний, если он есть
  }

  useEffect(() => {
    adjustHeight()
  }, [props.value])

  return (
    <textarea
      ref={textareaRef}
      className={cn(
        className,
        'text-gray-200 border border-gray-500 bg-gray-500/15 rounded-[20px] w-full min-h-37.5 h-fit p-2.5',
        'placeholder:text-[16px] placeholder:text-white/45',
        'focus-within:outline-gray-200 focus-within:outline',
        'overflow-hidden resize-none'
      )}
      onInput={handleInput} // используем объединенный обработчик
      {...props}
    />
  )
}