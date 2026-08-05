import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

interface MarkdownRendererProps {
  content: string;
  className?: string;
}

export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({ content, className = '' }) => {
  return (
    <div className={`markdown-content text-neutral-200 text-[14px] leading-relaxed space-y-2 ${className}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath]}
        rehypePlugins={[rehypeHighlight, rehypeKatex]}
        components={{
          h1: ({ children }) => <h1 className="text-lg font-semibold text-neutral-100 mt-3 mb-1.5">{children}</h1>,
          h2: ({ children }) => <h2 className="text-base font-semibold text-neutral-100 mt-2.5 mb-1">{children}</h2>,
          h3: ({ children }) => <h3 className="text-sm font-medium text-neutral-200 mt-2 mb-1">{children}</h3>,
          p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
          ul: ({ children }) => <ul className="list-disc list-inside space-y-1 my-1.5 pl-1">{children}</ul>,
          ol: ({ children }) => <ol className="list-decimal list-inside space-y-1 my-1.5 pl-1">{children}</ol>,
          li: ({ children }) => <li className="text-neutral-300">{children}</li>,
          blockquote: ({ children }) => (
            <blockquote className="border-l-2 border-primary/50 pl-3 my-2 text-neutral-400 italic bg-neutral-900/40 py-1 rounded-r">
              {children}
            </blockquote>
          ),
          table: ({ children }) => (
            <div className="overflow-x-auto my-2 rounded border border-neutral-800">
              <table className="min-w-full divide-y divide-neutral-800 text-xs text-left">{children}</table>
            </div>
          ),
          thead: ({ children }) => <thead className="bg-neutral-900/80 font-semibold text-neutral-300">{children}</thead>,
          th: ({ children }) => <th className="px-3 py-1.5 font-semibold text-neutral-200">{children}</th>,
          td: ({ children }) => <td className="px-3 py-1.5 border-t border-neutral-800/60 text-neutral-300">{children}</td>,
          code({ node, inline, className, children, ...props }: any) {
            if (inline) {
              return (
                <code className="bg-neutral-800/80 text-primary-300 px-1.5 py-0.5 rounded text-xs font-mono" {...props}>
                  {children}
                </code>
              );
            }
            return (
              <div className="my-2 rounded bg-neutral-950 border border-neutral-800/80 overflow-hidden font-mono text-xs">
                <pre className="p-3 overflow-x-auto text-neutral-200">{children}</pre>
              </div>
            );
          },
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
};
