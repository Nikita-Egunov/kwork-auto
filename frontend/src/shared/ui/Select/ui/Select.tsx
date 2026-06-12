import cn from '@/shared/lib'
import React, { useState, useRef, useEffect } from 'react'

interface SelectOption {
  value: string
  label: string
  disabled?: boolean
}

interface SelectProps {
  className?: string
  label?: string
  error?: string
  options: SelectOption[] | []
  value?: string
  onChange?: (value: string) => void
  placeholder?: string
  disabled?: boolean
}

export const Select = ({
  className,
  label,
  error,
  options,
  value,
  onChange,
  placeholder = 'Выберите что-то',
  disabled = false
}: SelectProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [selectedValue, setSelectedValue] = useState(value || '')
  const [highlightedIndex, setHighlightedIndex] = useState(-1)
  const selectRef = useRef<HTMLDivElement>(null)
  const selectedOption = options.find(option => option.value === selectedValue)
  const [filterValue, setFilterValue] = useState(selectedOption ? selectedOption.label : '')

  const filteredOptions = filterValue
    ? options.filter(option =>
      option.label.toLowerCase().includes(filterValue.toLowerCase())
    )
    : options

  const handleOptionClick = (optionValue: string) => {
    if (options.find(opt => opt.value === optionValue)?.disabled) return

    setSelectedValue(optionValue)
    if (onChange) onChange(optionValue)
    setIsOpen(false)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!isOpen) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault()
        setIsOpen(true)
      }
      return
    }

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault()
        setHighlightedIndex(prev => {
          const nextIndex = prev + 1
          return nextIndex >= filteredOptions.length ? 0 : nextIndex
        })
        break
      case 'ArrowUp':
        e.preventDefault()
        setHighlightedIndex(prev => {
          const nextIndex = prev - 1
          return nextIndex < 0 ? filteredOptions.length - 1 : nextIndex
        })
        break
      case 'Enter':
        e.preventDefault()
        if (highlightedIndex >= 0) {
          handleOptionClick(filteredOptions[highlightedIndex].value)
        }
        break
      case 'Escape':
        e.preventDefault()
        setIsOpen(false)
        break
    }
  }

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (selectRef.current && !selectRef.current.contains(event.target as Node)) {
        setIsOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [])

  useEffect(() => {
    if (value !== undefined) {
      setTimeout(() => {
        setSelectedValue(value)
      }, 0);
    }
  }, [value])

  useEffect(() => {
    const timer = setTimeout(() => {
      setHighlightedIndex(-1)
    }, 0)
    return () => clearTimeout(timer)
  }, [filterValue])

  useEffect(() => {
    const timer = setTimeout(() => {
      if (selectedOption) {
        setFilterValue(selectedOption.label)
      } else {
        setFilterValue('')
      }
    }, 0)
    return () => clearTimeout(timer)
  }, [selectedValue])

  return (
    <div className={cn(

      'text-gray-200 border border-gray-500 bg-gray-500/15 rounded-[20px] w-fit',
      'placeholder:text-[16px] placeholder:text-white/45',
      'focus-within:outline-gray-200 focus-within:outline ', className,
      disabled && ''
    )}>
      {label && (
        <label className="custom-select-label">
          {label}
        </label>
      )}
      <div
        ref={selectRef}
        className={`custom-select ${isOpen ? 'custom-select-open' : ''} ${error ? 'custom-select-error' : ''}`}
        onKeyDown={handleKeyDown}
        tabIndex={0}
      >
        <div
          className={cn(
            "custom-select-trigger p-2.5 text-white/45 flex items-center gap-2.5  cursor-pointer justify-between",
            selectedOption && 'text-white'
          )}
          onClick={() => !disabled && setIsOpen(!isOpen)}
          aria-haspopup="listbox"
          aria-expanded={isOpen}
        >
          <input
            type="text"
            value={filterValue}
            onChange={(e) => setFilterValue(e.target.value)}
            placeholder={placeholder}
            className="w-full border-b-gray-500 border-b focus:outline-none focus:border-b-gray-200"
          />
          <span className="ml-2.5 custom-select-arrow">
            {isOpen ? (
              <svg width="31" height="16" viewBox="0 0 31 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M0 15.4271L15.1191 0.698059L30.2382 15.4271" stroke="#6A7282" />
              </svg>
            ) : (
              <svg width="31" height="16" viewBox="0 0 31 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M-0.38092 0.371063L15.1191 14.3711L30.6191 0.371063" stroke="#6A7282" />
              </svg>
            )}
          </span>
        </div>

        {isOpen && (
          <div className='relative'>
            <ul className="custom-select-options max-h-75 scrollbar-thin scrollbar-track-gray-500 scrollbar-thumb-gray-300/60 overflow-y-auto border border-gray-500 w-full bg-gray-700 p-2.5 rounded-2xl absolute top-0 left-0 mt-1.25" role="listbox">
              {filteredOptions.map((option, index) => (
                <li
                  key={option.value}
                  className={cn(
                    'py-0.5 border-b border-gray-400 px-1.25 cursor-pointer',
                    'hover:font-bold',
                    option.value === selectedValue && 'bg-white/6 hover:font-normal cursor-auto',
                    index === highlightedIndex && '',
                    option.disabled && '',
                  )}
                  onClick={() => !option.disabled && handleOptionClick(option.value)}
                  role="option"
                  aria-selected={option.value === selectedValue}
                >
                  {option.label}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
      {error && <div className="custom-select-error-message">{error}</div>}
    </div>
  )
}
