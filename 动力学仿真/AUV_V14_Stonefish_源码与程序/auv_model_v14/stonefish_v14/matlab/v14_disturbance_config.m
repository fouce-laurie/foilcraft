function cfg=v14_disturbance_config(wave)
validateattributes(wave.enabled,{'numeric','logical'},{'scalar','binary'});
validateattributes(wave.amplitude_N,{'numeric'},{'scalar','real','finite','nonnegative'});
validateattributes(wave.period_s,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(wave.origin_s,{'numeric'},{'scalar','real','finite'});
cfg=[double(wave.enabled);wave.amplitude_N;wave.period_s;wave.origin_s];
end
