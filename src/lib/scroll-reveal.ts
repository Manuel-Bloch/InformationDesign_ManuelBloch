export function revealInline(container: HTMLElement | undefined, target: Element | null | undefined): void {
	if (!container || !target) return;
	const viewport = container.getBoundingClientRect();
	const item = target.getBoundingClientRect();
	if (item.left < viewport.left) {
		container.scrollLeft += item.left - viewport.left - 16;
	} else if (item.right > viewport.right) {
		container.scrollLeft += item.right - viewport.right + 16;
	}
}
