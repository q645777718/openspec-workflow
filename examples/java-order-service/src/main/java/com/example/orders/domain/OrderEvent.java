package com.example.orders.domain;

/**
 * 状态事件契约（跨进程）：四个字段即 Kafka 消息体。eventId 用于幂等，version 用于单调。
 */
public record OrderEvent(String eventId, String orderId, String status, int version) {

    public OrderStatus statusEnum() {
        return OrderStatus.valueOf(status);
    }
}
