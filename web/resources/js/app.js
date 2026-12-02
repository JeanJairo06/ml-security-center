import { Alpine, Livewire } from '../../vendor/livewire/livewire/dist/livewire.esm';
import appNavigation from './app-navigation';
import engineAvailability from './engine-availability';

Alpine.data('appNavigation', appNavigation);
Alpine.data('engineAvailability', engineAvailability);

Livewire.start();
