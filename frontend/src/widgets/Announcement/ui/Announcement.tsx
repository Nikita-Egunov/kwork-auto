import { useAiResponse } from '@/shared/api/hooks/useAiResponse';
import { useAnnouncements } from '@/shared/api/hooks/useAnnouncements';
import useBreakpoints from '@/shared/hooks';
import cn from '@/shared/lib';
import Textarea from '@/shared/ui';
import Approve from '@/shared/ui/Approve';
import Input from '@/shared/ui/Input';
import Refresh from '@/shared/ui/Refresh';
import Reject from '@/shared/ui/Reject';
import React, { useEffect, useState } from 'react';

interface AnnouncementProps {
  cost: {
    min: number;
    max: number;
  };
  title: string;
  text: string;
  response?: string;
  disableRefresh: boolean;
  id: number;
  onTextAriaChange: (e: React.ChangeEvent<HTMLTextAreaElement>) => void;
  onRemove?: (id: number) => void;
}

export const Announcement = ({
  cost,
  title: titleProps,
  text,
  response,
  disableRefresh,
  onTextAriaChange,
  id,
  onRemove
}: AnnouncementProps) => {
  const [fontSize, setFontSize] = useState(18);
  const [maxChars, setMaxChars] = useState(70);
  const [title, setTitle] = useState(titleProps);
  const { windowWidth, onBreakpoint } = useBreakpoints();
  const [isOpen, setIsOpen] = useState(false);
  const [textAriaValue, settextAriaValue] = useState(response);
  const { action } = useAnnouncements()
  const { aiResponseData, error, getAiResponse, isLoading } = useAiResponse()
  const [isVisible, setIsVisible] = useState(true)
  const [costS, setCostS] = useState(cost.min)

  const handleTextAriaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    settextAriaValue(e.target.value);
    onTextAriaChange(e);
  };

  const handleRefresh = async () => {
    await getAiResponse(id)
  }

  useEffect(() => {
    if (aiResponseData && !isLoading && !error) {
      setTimeout(() => {
        settextAriaValue(aiResponseData.aiResponse)
      }, 0);
    }
  }, [aiResponseData])

  const handleAppruve = async () => {
    if (!textAriaValue || textAriaValue.length === 0) return

    await action({
      approve: true,
      id: id,
      response: textAriaValue,
      price: costS,
    })

    if (onRemove) {
      onRemove(id)
    } else {
      setIsVisible(false)
    }
  }

  const handleReject = async () => {
    await action({
      id: id,
      approve: false,
    })

    if (onRemove) {
      onRemove(id)
    } else {
      setIsVisible(false)
    }
  }


  useEffect(() => {
    onBreakpoint({
      '2xl': () => setFontSize(18),
      xl: () => setFontSize(14),
      lg: () => setMaxChars(40),
      md: () => setMaxChars(20),
      sm: () => setMaxChars(20),
    });
  }, [onBreakpoint, windowWidth]);

  useEffect(() => {
    setTimeout(() => {
      setTitle((prev) => {
        if (prev.length > maxChars) {
          return prev.slice(0, maxChars - 3) + '...';
        }
        return prev;
      });
    }, 0);
  }, [maxChars]);

  const handelOpen = () => {
    setIsOpen((prev) => !prev);
  };

  if (!isVisible) return null

  return (
    <div className="p-2.5 border-y border-gray-500">
      <div className="flex items-center gap-5 cursor-pointer">
        <div
          onClick={handelOpen}
          className="grid gap-2.5 grid-cols-4 lg:grid-cols-10 items-center w-full"
        >
          <button
            className={cn(
              'transition-all duration-300 w-fit cursor-pointer',
              isOpen && 'rotate-180'
            )}
          >
            <svg
              width="34"
              height="16"
              viewBox="0 0 34 16"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path d="M0 0.375275L17 15.3435L34 0.375275" stroke="white" />
            </svg>
          </button>
          <p
            className="hidden col-span-2 sm:block font-bold text-nowrap"
            style={{
              fontSize: `${fontSize}px`,
            }}
          >
            {cost.min} ₽ - {cost.max} ₽
          </p>
          <h3
            className="font-bold col-span-3 sm:col-span-2 lg:col-span-6"
            style={{
              fontSize: `${fontSize}px`,
            }}
          >
            {title}
          </h3>
        </div>
        <div className="flex gap-2.5">
          <Reject className="cursor-pointer" onClick={handleReject} />
          <Approve className="cursor-pointer" onClick={handleAppruve} />
        </div>
      </div>
      {isOpen && (
        <div className="">
          <div className='flex gap-2.5 justify-between items-center border-b border-gray-500 mb-1 py-1'>
            <h3 className="xl:hidden text-2xl font-bold">
              {titleProps}
            </h3>
            <a target='_blank' href={`https://kwork.ru/projects/${id}/view`}>Ссылка</a>
          </div>
          <p className="sm:hidden text-lg font-medium mb-2.5">Цена: {cost.min} ₽ - {cost.max} ₽</p>
          <p>{text}</p>
          <div className="flex justify-between items-center mt-2.5 py-1">
            <h4 className="font-bold text-xl">Ваш отклик</h4>
            <Refresh
              onClick={handleRefresh}
              disabled={disableRefresh}
              className={cn("cursor-pointer",
                isLoading && "animate-spin",
                error && 'animate-shake'
              )}
            />
          </div>
          <Textarea
            className=""
            placeholder="Ваш отклик"
            value={textAriaValue}
            onChange={handleTextAriaChange}
          />
          <Input
            placeholder='Цена'
            value={costS}
            onChange={e => setCostS(Number(e.target.value))}
          />
        </div>
      )}
    </div>
  );
};
