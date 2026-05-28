import NavigationSidebar from "@/widgets/NavigationSidebar";
import type { FC } from "react";

export const HomePage: FC = () => {
  return (
    <>
      <main>
        <div className="container py-2.5 h-screen border-x border-gray-500">
          <div className="grid grid-cols-3">
            <NavigationSidebar />
          </div>
        </div>
      </main>
    </>
  );
};