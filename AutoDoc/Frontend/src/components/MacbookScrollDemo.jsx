import React from "react";
import { MacbookScroll } from "@/components/ui/macbook-scroll";

export function MacbookScrollDemo() {
  return (
    <div className="w-full overflow-visible">
      <MacbookScroll
        title={
          <span>
            AutoDoc in Action. <br /> See your README come to life.
          </span>
        }
        src="/FeyUI.mp4"
        showGradient={false}
      />
    </div>
  );
}
