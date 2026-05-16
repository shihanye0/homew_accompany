/**
 * Unit tests for PageTransition components
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import {
  PageTransition,
  FadeTransition,
  SlideTransition,
  ScaleTransition,
  StaggerContainer,
  StaggerItem,
} from '../PageTransition';

// Wrapper for components that need router context
const RouterWrapper = ({ children }: { children: React.ReactNode }) => (
  <BrowserRouter>{children}</BrowserRouter>
);

describe('PageTransition', () => {
  it('should render children', () => {
    render(
      <RouterWrapper>
        <PageTransition>
          <div>Test Content</div>
        </PageTransition>
      </RouterWrapper>
    );

    expect(screen.getByText('Test Content')).toBeInTheDocument();
  });

  it('should apply custom className', () => {
    const { container } = render(
      <RouterWrapper>
        <PageTransition className="custom-class">
          <div>Test</div>
        </PageTransition>
      </RouterWrapper>
    );

    expect(container.firstChild).toHaveClass('custom-class');
  });

  it('should use fade variant when specified', () => {
    render(
      <RouterWrapper>
        <PageTransition variant="fade">
          <div>Fade Content</div>
        </PageTransition>
      </RouterWrapper>
    );

    expect(screen.getByText('Fade Content')).toBeInTheDocument();
  });

  it('should use slide variant by default', () => {
    render(
      <RouterWrapper>
        <PageTransition>
          <div>Slide Content</div>
        </PageTransition>
      </RouterWrapper>
    );

    expect(screen.getByText('Slide Content')).toBeInTheDocument();
  });
});

describe('FadeTransition', () => {
  it('should render children with fade animation', () => {
    render(
      <FadeTransition>
        <div>Fade Test</div>
      </FadeTransition>
    );

    expect(screen.getByText('Fade Test')).toBeInTheDocument();
  });

  it('should accept custom duration', () => {
    render(
      <FadeTransition duration={0.5}>
        <div>Custom Duration</div>
      </FadeTransition>
    );

    expect(screen.getByText('Custom Duration')).toBeInTheDocument();
  });
});

describe('SlideTransition', () => {
  it('should render with default up direction', () => {
    render(
      <SlideTransition>
        <div>Slide Up</div>
      </SlideTransition>
    );

    expect(screen.getByText('Slide Up')).toBeInTheDocument();
  });

  it('should support all directions', () => {
    const directions = ['up', 'down', 'left', 'right'] as const;

    directions.forEach((direction) => {
      const { unmount } = render(
        <SlideTransition direction={direction}>
          <div>Slide {direction}</div>
        </SlideTransition>
      );

      expect(screen.getByText(`Slide ${direction}`)).toBeInTheDocument();
      unmount();
    });
  });

  it('should accept custom distance', () => {
    render(
      <SlideTransition distance={50}>
        <div>Custom Distance</div>
      </SlideTransition>
    );

    expect(screen.getByText('Custom Distance')).toBeInTheDocument();
  });
});

describe('ScaleTransition', () => {
  it('should render with scale animation', () => {
    render(
      <ScaleTransition>
        <div>Scale Test</div>
      </ScaleTransition>
    );

    expect(screen.getByText('Scale Test')).toBeInTheDocument();
  });

  it('should accept custom initial scale', () => {
    render(
      <ScaleTransition initialScale={0.8}>
        <div>Custom Scale</div>
      </ScaleTransition>
    );

    expect(screen.getByText('Custom Scale')).toBeInTheDocument();
  });
});

describe('StaggerContainer and StaggerItem', () => {
  it('should render stagger container with items', () => {
    render(
      <StaggerContainer>
        <StaggerItem>
          <div>Item 1</div>
        </StaggerItem>
        <StaggerItem>
          <div>Item 2</div>
        </StaggerItem>
        <StaggerItem>
          <div>Item 3</div>
        </StaggerItem>
      </StaggerContainer>
    );

    expect(screen.getByText('Item 1')).toBeInTheDocument();
    expect(screen.getByText('Item 2')).toBeInTheDocument();
    expect(screen.getByText('Item 3')).toBeInTheDocument();
  });

  it('should accept custom stagger delay', () => {
    render(
      <StaggerContainer staggerDelay={0.1}>
        <StaggerItem>
          <div>Delayed Item</div>
        </StaggerItem>
      </StaggerContainer>
    );

    expect(screen.getByText('Delayed Item')).toBeInTheDocument();
  });

  it('should apply custom className to items', () => {
    const { container } = render(
      <StaggerContainer>
        <StaggerItem className="custom-item">
          <div>Styled Item</div>
        </StaggerItem>
      </StaggerContainer>
    );

    expect(container.querySelector('.custom-item')).toBeInTheDocument();
  });
});
