
import { useState, useEffect, useCallback } from 'react';

const STORAGE_KEY_PREFIX = 'sports_meet_config_';

/**
 * Custom hook to manage scheduling configuration with localStorage persistence
 * @param {string|number} meetId - The ID of the current sports meet
 * @param {Object} defaultConfig - Optional default configuration
 * @returns {[Object, Function]} - [config, saveConfig]
 */
export const useSchedulingConfig = (meetId, defaultConfig = {}) => {
    const [config, setConfig] = useState(defaultConfig);

    // Load config from localStorage when meetId changes
    useEffect(() => {
        if (!meetId) return;

        try {
            const storedData = localStorage.getItem(STORAGE_KEY_PREFIX + meetId);
            if (storedData) {
                const parsedData = JSON.parse(storedData);
                // Deep merge with defaults could be better, but for now simple overwrite + spread defaults
                setConfig({ ...defaultConfig, ...parsedData });
            } else {
                setConfig(defaultConfig);
            }
        } catch (error) {
            console.error('Failed to load scheduling config from localStorage:', error);
        }
    }, [meetId]); // Removed defaultConfig dependency to prevent infinite loops due to unstable reference

    // Save config function
    const saveConfig = useCallback((newConfig) => {
        if (!meetId) {
            console.warn('Cannot save config: meetId is missing');
            return;
        }

        try {
            // Update state
            setConfig(prev => {
                const updated = { ...prev, ...newConfig };
                // Validating serializability (though simple objects usually fine)
                const serialized = JSON.stringify(updated);
                localStorage.setItem(STORAGE_KEY_PREFIX + meetId, serialized);
                return updated;
            });
        } catch (error) {
            console.error('Failed to save scheduling config to localStorage:', error);
        }
    }, [meetId]);

    return [config, saveConfig];
};

export default useSchedulingConfig;
