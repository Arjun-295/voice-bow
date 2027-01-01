/**
 * Maps transient string IDs (e.g. "e1", "e2") to actual DOM elements on the active page.
 */
export class ElementMapper {
  private static instance: ElementMapper;
  private idToElementMap: Map<string, HTMLElement> = new Map();
  private elementToIdMap: WeakMap<HTMLElement, string> = new WeakMap();
  private currentCounter: number = 1;

  public static getInstance(): ElementMapper {
    if (!ElementMapper.instance) {
      ElementMapper.instance = new ElementMapper();
    }
    return ElementMapper.instance;
  }

  /**
   * Resets mappings for a new DOM state capture.
   */
  public reset(): void {
    this.idToElementMap.clear();
    this.currentCounter = 1;
  }

  /**
   * Assigns or retrieves a unique ground ID for an element.
   */
  public registerElement(element: HTMLElement): string {
    const existingId = this.elementToIdMap.get(element);
    if (existingId && this.idToElementMap.has(existingId)) {
      return existingId;
    }

    const newId = `e${this.currentCounter++}`;
    this.idToElementMap.set(newId, element);
    this.elementToIdMap.set(element, newId);
    return newId;
  }

  /**
   * Retrieves the DOM element corresponding to an agent element_id.
   */
  public getElement(id: string): HTMLElement | null {
    return this.idToElementMap.get(id) || null;
  }
}
