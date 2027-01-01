import { ElementMapper } from './elementMapper';

export interface ExtractedElement {
  id: string;
  role: string;
  name: string;
  tag: string;
  placeholder?: string;
  value?: string;
  is_interactive: boolean;
}

export interface ExtractedPageState {
  url: string;
  title: string;
  elements: ExtractedElement[];
}

export class DomExtractor {
  private mapper: ElementMapper;

  constructor() {
    this.mapper = ElementMapper.getInstance();
  }

  private isVisible(el: HTMLElement): boolean {
    if (!el || el.offsetParent === null) return false;
    const style = window.getComputedStyle(el);
    return style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0';
  }

  public extractState(): ExtractedPageState {
    this.mapper.reset();

    const selector = [
      'button',
      'a[href]',
      'input:not([type="hidden"])',
      'textarea',
      'select',
      '[role="button"]',
      '[role="link"]',
      '[role="textbox"]',
      '[role="searchbox"]',
      '[tabindex]:not([tabindex="-1"])',
    ].join(',');

    const candidates = Array.from(document.querySelectorAll<HTMLElement>(selector));
    const extracted: ExtractedElement[] = [];

    for (const el of candidates) {
      if (!this.isVisible(el)) continue;

      const id = this.mapper.registerElement(el);
      const tag = el.tagName.toLowerCase();
      const role = el.getAttribute('role') || tag;
      
      const name =
        el.getAttribute('aria-label') ||
        el.innerText?.slice(0, 100).trim() ||
        el.getAttribute('title') ||
        el.getAttribute('name') ||
        '';

      const placeholder = (el as HTMLInputElement).placeholder || undefined;
      const value = (el as HTMLInputElement).value || undefined;

      extracted.push({
        id,
        role,
        name,
        tag,
        placeholder,
        value,
        is_interactive: true
      });

      // Avoid token blowout by capping to 80 primary elements
      if (extracted.length >= 80) break;
    }

    return {
      url: window.location.href,
      title: document.title,
      elements: extracted,
    };
  }
}
