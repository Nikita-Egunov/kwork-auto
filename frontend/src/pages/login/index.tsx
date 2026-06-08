import { useAuth } from '@/shared/api/hooks/useAuth'
import cn from '@/shared/lib'
import React, { useEffect, useState } from 'react'

export const LoginPage = () => {
  const { error, isLoading, login } = useAuth()
  const [loginInput, setLoginInput] = useState('')
  const [pass, setPass] = useState('')
  const [canSubmit, setCanSubmit] = useState(false)

  const handleSubmit = (e: React.SubmitEvent<HTMLFormElement>) => {
    e.preventDefault()

    login({
      login: loginInput,
      password: pass,
    })
  }

  const handleInputLogin = (e: React.ChangeEvent<HTMLInputElement, HTMLInputElement>) => {
    setLoginInput(e.target.value)
  }
  const handleInputPass = (e: React.ChangeEvent<HTMLInputElement, HTMLInputElement>) => {
    setPass(e.target.value)
  }

  useEffect(() => {
    if (loginInput.length > 0 && pass.length > 0) {
      setTimeout(() => {
        setCanSubmit(true)
      }, 0);
    } else {
      setTimeout(() => {
        setCanSubmit(false)
      }, 0);
    }
  }, [loginInput, pass])

  return (
    <div className='h-screen container flex justify-center items-center'>
      <form onSubmit={handleSubmit} className='w-full bg-gray-900 p-5 rounded-2xl'>
        <div className='gap-2.5 flex items-center'>
          <div className='w-full'>
            <input value={loginInput} onChange={handleInputLogin} name="login" className='w-full border-b border-gray-500 block focus-visible:outline-none focus-visible:border-b-gray-200' placeholder='login от kwork' type="text" />
            <input value={pass} onChange={handleInputPass} name="password" className='w-full border-b border-gray-500 pt-2.5 block focus-visible:outline-none focus-visible:border-b-gray-200' placeholder='Пароль' type="text" />
          </div>
          <button disabled={!canSubmit} className={cn('w-10 focus-visible:outline focus-visible:outline-gray-200 cursor-pointer group h-10 border-4 border-gray-500 flex justify-center items-center rounded-full -mb-2.5',
            'relative',
            !canSubmit && 'cursor-not-allowed'
          )}>
            {canSubmit && (
              <span className='opacity-0 group-hover:opacity-100 group-hover:animate-ping transition-all block absolute top-1/2 left-1/2 -translate-1/2 w-full h-full bg-gray-500 scale-105 rounded-full blur-xl'></span>
            )}
            <span className='overflow-hidden block h-full w-full'>
              <svg className={cn('fill-gray-500',
                isLoading && 'animate-slide',
                canSubmit && 'group-hover:animate-slide',
              )} xmlns="http://www.w3.org/2000/svg" viewBox="0 -960 960 960"><path d="M647-440H160v-80h487L423-744l57-56 320 320-320 320-57-56 224-224Z" /></svg>
            </span>
          </button>
        </div>
        {error && <p className='text-gray-500 mt-2.5'>{error}</p>}
      </form>
    </div>
  )
}
