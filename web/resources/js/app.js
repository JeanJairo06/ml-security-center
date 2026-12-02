import { Alpine, Livewire } from '../../vendor/livewire/livewire/dist/livewire.esm';
import appNavigation from './app-navigation';

Alpine.data('appNavigation', appNavigation);

Livewire.start();
