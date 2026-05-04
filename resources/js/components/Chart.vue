<template>
    <div class="criteria-container">
        <h3 class="criteria-title">{{ title }}</h3>

        <!-- Полоска прогресса -->
        <div class="progress-bar">
            <div
                class="progress-fill"
                :style="{ background: progressColor, width: overallPercent + '%', transition: 'width 0.6s cubic-bezier(0.175, 0.885, 0.32, 2.2)' }"
            ></div>
        </div>

        <!-- Список критериев -->
        <div class="criteria-list">
            <div v-for="(value, key) in avgAttributes" :key="key" class="criteria-item">
                <span class="criteria-name">{{ key }}</span>
                <span class="criteria-value">{{ value }} / {{ key === 'impression' ? 10 : 5 }}</span>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'Chart',
    props: {
        avgAttributes: {
            type: Object,
            required: true
        },
        title: {
            type: String,
            default: 'Средние результаты'
        },
        progressColor:{
            type: String,
            required: true,
        }
    },
    computed: {
        overallPercent() {
            // Общий процент заполнения для полоски
            const keys = Object.keys(this.avgAttributes);
            const sum = keys.reduce((acc, key) => {
                const max = key === 'impression' ? 10 : 5;
                return acc + this.avgAttributes[key] / max;
            }, 0);
            return (sum / keys.length) * 100;
        }
    }
};
</script>

<style scoped>
.criteria-container {
    max-width: 400px;
    margin: auto;
    font-family: sans-serif;
}

.criteria-title {
    text-align: center;
    font-weight: bold;
    margin-bottom: 10px;
}

/* Полоска прогресса */
.progress-bar {
    width: 100%;
    height: 20px;
    background: #eee;
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 15px;
}

.progress-fill {
    height: 100%;
    border-radius: 10px;
}

/* Список критериев */
.criteria-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.criteria-item {
    display: flex;
    justify-content: space-between;
    font-size: 14px;
}
</style>
