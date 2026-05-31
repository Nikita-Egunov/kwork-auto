import WorkList from '@/features/WorkList';
import NavigationSidebar from '@/widgets/NavigationSidebar';
import type { FC } from 'react';

export const HomePage: FC = () => {
  return (
    <>
      <main>
        <div className="container px-0 py-2.5 h-screen overflow-hidden border-x border-gray-500">
          <div className="flex flex-col-reverse md:grid h-full md:grid-cols-3">
            <NavigationSidebar />
            <WorkList />
          </div>
        </div>
      </main>
    </>
  );
};
