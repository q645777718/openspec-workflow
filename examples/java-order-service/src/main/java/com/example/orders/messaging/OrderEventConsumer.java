package com.example.orders.messaging;

import com.example.orders.domain.OrderEvent;
import com.example.orders.repo.DeliveryLogRepository;
import com.example.orders.service.OrderStatusService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.support.Acknowledgment;
import org.springframework.stereotype.Component;

@Component
@ConditionalOnProperty(name = "app.consumer.enabled", havingValue = "true", matchIfMissing = true)
public class OrderEventConsumer {

    private final ObjectMapper mapper;
    private final OrderStatusService service;
    private final DeliveryLogRepository deliveryLog;

    public OrderEventConsumer(ObjectMapper mapper, OrderStatusService service,
                              DeliveryLogRepository deliveryLog) {
        this.mapper = mapper;
        this.service = service;
        this.deliveryLog = deliveryLog;
    }

    /**
     * 消费真实 broker 事件；成功后手动 ack。抛异常 ⇒ 不 ack ⇒ 重投。
     */
    @KafkaListener(topics = "${app.topic}", groupId = "${app.group}")
    public void onMessage(String payload, Acknowledgment ack) throws Exception {
        OrderEvent event = mapper.readValue(payload, OrderEvent.class);
        deliveryLog.record(event.eventId(), event.orderId());
        service.applyEvent(event);
        ack.acknowledge();
    }
}
