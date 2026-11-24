package com.example.orders.service;

import com.example.orders.domain.OrderEvent;
import com.example.orders.domain.OrderRecord;

/**
 * 允许测试在被写之后、提交之前注入失败（用于事务回滚 + 重投验证）。
 * 生产默认 no-op。
 */
public interface ApplyInterceptor {
    default void afterStateWrite(OrderEvent event, OrderRecord before) {
    }
}
