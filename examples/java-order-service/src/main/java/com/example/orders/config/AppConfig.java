package com.example.orders.config;

import com.example.orders.service.ApplyInterceptor;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.listener.DefaultErrorHandler;
import org.springframework.util.backoff.FixedBackOff;

@Configuration
public class AppConfig {

    @Bean
    @ConditionalOnProperty(name = "app.interceptor.enabled", havingValue = "true", matchIfMissing = true)
    public ApplyInterceptor applyInterceptor() {
        return new ApplyInterceptor() {
        };
    }

    /** 重试 3 次后放弃；用于验证事务回滚 + 重投。 */
    @Bean
    public DefaultErrorHandler kafkaErrorHandler() {
        return new DefaultErrorHandler(new FixedBackOff(0L, 3L));
    }
}
