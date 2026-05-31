import useBreakpoints from '@/shared/hooks'
import cn from '@/shared/lib'
import Textarea from '@/shared/ui'
import Approve from '@/shared/ui/Approve'
import Refresh from '@/shared/ui/Refresh'
import Reject from '@/shared/ui/Reject'
import React, { useEffect, useState } from 'react'

interface AnnouncementProps {
  cost: number
  title: string
  text: string
  response?: string
  disableRefresh: boolean
  onRefresh: () => void
  onApprove: () => void
  onReject: () => void
  onTextAriaChange: (e: React.ChangeEvent<HTMLTextAreaElement>) => void
}

export const Announcement = ({
  cost,
  title: titleProps,
  text,
  response,
  disableRefresh,
  onRefresh,
  onApprove,
  onReject,
  onTextAriaChange
}: AnnouncementProps) => {
  const [fontSize, setFontSize] = useState(18)
  const [maxChars, setMaxChars] = useState(70)
  const [title, setTitle] = useState(titleProps)
  const { windowWidth, onBreakpoint } = useBreakpoints()
  const [isOpen, setIsOpen] = useState(false)
  const [textAriaValue, settextAriaValue] = useState(response)

  const handleTextAriaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    settextAriaValue(e.target.value)
    onTextAriaChange(e)
  }

  useEffect(() => {
    onBreakpoint({
      '2xl': () => setFontSize(18),
      'xl': () => setFontSize(14),
      'lg': () => setMaxChars(40),
      'md': () => setMaxChars(20),
      'sm': () => setMaxChars(20),
    })
  }, [onBreakpoint, windowWidth])

  useEffect(() => {
    setTimeout(() => {
      setTitle((prev) => {
        if (prev.length > maxChars) {
          return prev.slice(0, maxChars - 3) + '...'
        }
        return prev
      })
    }, 0);
  }, [maxChars])

  const handelOpen = () => {
    setIsOpen(prev => !prev)
  }

  return (
    <div className='p-2.5 border-y border-gray-500'>
      <div className='flex items-center gap-5 cursor-pointer'>
        <div onClick={handelOpen} className='grid gap-2.5 grid-cols-4 lg:grid-cols-10 items-center w-full'>
          <button
            className={cn(
              'transition-all duration-300 w-fit',
              isOpen && 'rotate-180'
            )}
          >
            <svg width="34" height="16" viewBox="0 0 34 16" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M0 0.375275L17 15.3435L34 0.375275" stroke="white" />
            </svg>
          </button>
          <p
            className='hidden sm:block font-bold'
            style={{
              fontSize: `${fontSize}px`
            }}
          >{cost}</p>
          <h3
            className='font-bold col-span-3 sm:col-span-2 lg:col-span-8'
            style={{
              fontSize: `${fontSize}px`
            }}
          >{title}</h3>
        </div>
        <div className='flex gap-2.5'>
          <Reject className='cursor-pointer' onClick={onReject} />
          <Approve className='cursor-pointer' onClick={onApprove} />
        </div>
      </div>
      {isOpen && (
        <div className='mt-2.5'>
          <p
            className='block sm:hidden font-bold text-xl'
          >Цена: {cost}</p>
          <p>{text}</p>
          <div className='flex justify-between items-center mt-2.5'>
            <h4 className='font-medium text-[24px]'>Ваш отклик</h4>
            <Refresh
              onClick={onRefresh}
              disabled={disableRefresh}
              className='cursor-pointer'
            />
          </div>
          <Textarea
            className='mt-2.5'
            placeholder='Ваш отклик'
            value={textAriaValue}
            onChange={handleTextAriaChange}
          />
        </div>
      )}
    </div>
  )
}
