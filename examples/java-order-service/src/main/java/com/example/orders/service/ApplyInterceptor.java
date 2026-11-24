package com.example.orders.service;

import com.example.orders.domain.OrderEvent;
import com.example.orders.domain.OrderRecord;

/**
 * TEST-ONLY SEAM: lets tests fail after the state write but before commit, to
 * prove the transaction rolls back and redelivery applies exactly once. The
 * default bean is a no-op; do not copy this seam into production code.
 */
public interface ApplyInterceptor {
    default void afterStateWrite(OrderEvent event, OrderRecord before) {
    }
}
